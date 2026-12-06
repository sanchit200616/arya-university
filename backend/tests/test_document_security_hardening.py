"""Synthetic regression tests for document security boundaries."""
import subprocess
import sys
import zipfile
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from app.services import document_intelligence as di


@pytest.fixture
def scanner(monkeypatch, tmp_path):
    binary = tmp_path / 'clamscan.exe'
    binary.touch()
    document = tmp_path / 'synthetic & document.txt'
    document.write_text('Synthetic document', encoding='utf-8')
    monkeypatch.setattr(di.shutil, 'which', lambda _: str(binary))
    return binary, document


@pytest.mark.parametrize('code,status', [(0,'CLEAN'), (1,'INFECTED'), (2,'ERROR'), (99,'ERROR')])
def test_scanner_return_codes(monkeypatch, scanner, code, status):
    _, document = scanner
    monkeypatch.setattr(di.subprocess, 'run', lambda *a, **k: SimpleNamespace(returncode=code, stderr='PRIVATE_MARKER', stdout='PRIVATE_MARKER'))
    result = di.scan_with_clamav(str(document))
    assert result['status'] == status
    assert result['available'] is True
    assert 'PRIVATE_MARKER' not in str(result)


@pytest.mark.parametrize('error', [OSError('PRIVATE_MARKER'), subprocess.TimeoutExpired('PRIVATE_MARKER',20)])
def test_scanner_failure_is_sanitized(monkeypatch, scanner, caplog, error):
    def fail(*a, **k):
        raise error
    monkeypatch.setattr(di.subprocess, 'run', fail)
    result = di.scan_with_clamav(str(scanner[1]))
    assert result['status'] == 'ERROR'
    assert 'PRIVATE_MARKER' not in str(result) + caplog.text


def test_scanner_execution_arguments(monkeypatch, scanner):
    binary, document = scanner
    run = MagicMock(return_value=SimpleNamespace(returncode=0))
    monkeypatch.setattr(di.subprocess, 'run', run)
    assert di.scan_with_clamav(str(document))['status'] == 'CLEAN'
    args, kwargs = run.call_args
    assert args[0] == [str(binary.resolve()), '--no-summary', str(document.resolve())]
    assert kwargs['shell'] is False
    assert kwargs['timeout'] == 20
    assert kwargs['capture_output'] is True


def test_missing_document_not_executed(monkeypatch, scanner):
    run = MagicMock()
    monkeypatch.setattr(di.subprocess, 'run', run)
    assert di.scan_with_clamav(str(scanner[1].with_name('missing.txt')))['status'] == 'ERROR'
    run.assert_not_called()


def test_directory_not_scanned(monkeypatch, scanner):
    run = MagicMock()
    monkeypatch.setattr(di.subprocess, 'run', run)
    assert di.scan_with_clamav(str(scanner[1].parent))['status'] == 'ERROR'
    run.assert_not_called()


def test_scanner_fallback(monkeypatch, scanner):
    monkeypatch.setattr(di.shutil, 'which', lambda name: str(scanner[0]) if name == 'clamscan' else None)
    monkeypatch.setattr(di.subprocess, 'run', MagicMock(return_value=SimpleNamespace(returncode=0)))
    assert di.scan_with_clamav(str(scanner[1]))['status'] == 'CLEAN'


@pytest.mark.parametrize('extension,content', [('.png',b'bad'),('.jpg',b'bad'),('.docx',b'bad'),('.doc',b'bad'),('.txt',b'a\x00b')])
def test_invalid_signatures(extension, content):
    assert not di.validate_document('synthetic'+extension, content)[0]


def test_text_limit(tmp_path):
    path = tmp_path / 'long.txt'
    path.write_text('x'*13000, encoding='utf-8')
    result = di.extract_text(str(path), '.TXT')
    assert result['available'] and result['text'] == 'x'*12000


def test_invalid_utf8(tmp_path):
    path = tmp_path / 'invalid.txt'
    path.write_bytes(b'a\xffb')
    assert di.extract_text(str(path), '.txt')['text'] == 'a\ufffdb'


def test_missing_text_sanitized(tmp_path, caplog):
    result = di.extract_text(str(tmp_path/'PRIVATE_MARKER.txt'), '.txt')
    assert result['method'] == 'error' and result['text'] == ''
    assert 'PRIVATE_MARKER' not in str(result)+caplog.text


def test_legacy_doc_extraction_unsupported():
    result = di.extract_text('synthetic.doc', '.doc')
    assert result['available'] is False and result['method'] == 'unsupported'


@pytest.mark.parametrize('encrypted,pages', [(True,1),(False,51)])
def test_pdf_restrictions(monkeypatch, encrypted, pages):
    document = MagicMock()
    document.needs_pass = encrypted
    document.__len__.return_value = pages
    context = MagicMock()
    context.__enter__.return_value = document
    monkeypatch.setitem(sys.modules, 'pymupdf', SimpleNamespace(open=MagicMock(return_value=context)))
    result = di.extract_text('synthetic.pdf', '.pdf')
    assert result['method'] == 'restricted' and result['text'] == ''
    document.__iter__.assert_not_called()
    context.__exit__.assert_called_once()


def test_pdf_text_cap_and_close(monkeypatch):
    page = MagicMock()
    page.get_text.return_value = 'x'*13000
    document = MagicMock()
    document.needs_pass = False
    document.__len__.return_value = 2
    document.__iter__.return_value = iter([page,page])
    context = MagicMock()
    context.__enter__.return_value = document
    monkeypatch.setitem(sys.modules, 'pymupdf', SimpleNamespace(open=MagicMock(return_value=context)))
    assert di.extract_text('synthetic.pdf','.pdf')['text'] == 'x'*12000
    page.get_text.assert_called_once()
    context.__exit__.assert_called_once()


@pytest.mark.parametrize('size,restricted', [((5000,5000),True),((100,100),False)])
def test_image_limit_and_ocr_timeout_argument(monkeypatch,size,restricted):
    image = MagicMock()
    image.size = size
    context = MagicMock()
    context.__enter__.return_value = image
    monkeypatch.setitem(sys.modules,'PIL',SimpleNamespace(Image=SimpleNamespace(open=MagicMock(return_value=context))))
    ocr = MagicMock(return_value='x'*13000)
    monkeypatch.setitem(sys.modules,'pytesseract',SimpleNamespace(image_to_string=ocr))
    result = di.extract_text('synthetic.png','.png')
    if restricted:
        assert result['method'] == 'restricted'
        ocr.assert_not_called()
    else:
        assert result['text'] == 'x'*12000
        ocr.assert_called_once_with(image,timeout=15)
    context.__exit__.assert_called_once()


def test_ocr_failure_sanitized(monkeypatch,caplog):
    context = MagicMock()
    context.__enter__.return_value.size = (100,100)
    monkeypatch.setitem(sys.modules,'PIL',SimpleNamespace(Image=SimpleNamespace(open=MagicMock(return_value=context))))
    monkeypatch.setitem(sys.modules,'pytesseract',SimpleNamespace(image_to_string=MagicMock(side_effect=RuntimeError('PRIVATE_MARKER'))))
    result = di.extract_text('synthetic.png','.png')
    assert result['method'] == 'error'
    assert 'PRIVATE_MARKER' not in str(result)+caplog.text
    context.__exit__.assert_called_once()


def make_archive(tmp_path, extra=None, compression=zipfile.ZIP_STORED):
    path = tmp_path/'synthetic.docx'
    with zipfile.ZipFile(path,'w',compression=compression) as archive:
        archive.writestr('[Content_Types].xml','types')
        archive.writestr('word/document.xml','document')
        if extra:
            archive.writestr(*extra)
    return path


def test_docx_preflight_accepts_required_entries(tmp_path):
    assert di._validate_docx_archive(str(make_archive(tmp_path)))


@pytest.mark.parametrize('name',['../outside.xml','/absolute.xml','C:/outside.xml','word/../../outside.xml','word\\..\\..\\outside.xml'])
def test_docx_unsafe_paths(tmp_path,name):
    path = make_archive(tmp_path,(name,'synthetic'))
    assert di.extract_text(str(path),'.docx')['method'] == 'restricted'


@pytest.mark.parametrize('constant,limit', [('MAX_DOCX_ENTRIES',1),('MAX_DOCX_ENTRY_BYTES',3),('MAX_DOCX_UNCOMPRESSED_BYTES',8)])
def test_docx_resource_limits(monkeypatch,tmp_path,constant,limit):
    monkeypatch.setattr(di,constant,limit)
    assert di.extract_text(str(make_archive(tmp_path)),'.docx')['method'] == 'restricted'


def test_docx_compression_ratio(monkeypatch,tmp_path):
    monkeypatch.setattr(di,'MAX_DOCX_COMPRESSION_RATIO',10)
    path = make_archive(tmp_path,('word/extra.xml','x'*4096),zipfile.ZIP_DEFLATED)
    assert di.extract_text(str(path),'.docx')['method'] == 'restricted'


def test_docx_missing_required_entries(tmp_path):
    path = tmp_path/'missing.docx'
    with zipfile.ZipFile(path,'w') as archive:
        archive.writestr('word/document.xml','synthetic')
    assert di.extract_text(str(path),'.docx')['method'] == 'restricted'


def test_docx_duplicate_entries(tmp_path):
    path = make_archive(tmp_path)
    with zipfile.ZipFile(path,'a') as archive:
        with pytest.warns(UserWarning,match='Duplicate name'):
            archive.writestr('word/document.xml','duplicate')
    assert di.extract_text(str(path),'.docx')['method'] == 'restricted'


def test_docx_corrupt_archive(tmp_path):
    path = tmp_path/'corrupt.docx'
    path.write_bytes(b'PK\x03\x04invalid')
    assert di.extract_text(str(path),'.docx')['method'] == 'error'


def test_docx_text_cap(monkeypatch,tmp_path):
    path = make_archive(tmp_path)
    document = SimpleNamespace(paragraphs=[SimpleNamespace(text='x'*13000)])
    monkeypatch.setitem(sys.modules,'docx',SimpleNamespace(Document=MagicMock(return_value=document)))
    assert di.extract_text(str(path),'.docx')['text'] == 'x'*12000
