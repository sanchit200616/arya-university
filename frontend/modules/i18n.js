/* Local UI translation: only explicitly mapped interface strings, never user data. */
const uiKeys = ['Home','About','Academics','Admissions','Programmes','Research','Contact','Sign in','Sign up','Password','Continue','Create account','Fees','Scholarships','Eligibility','Student Life','International','Search','Language','Documents','Notifications','Apply now','Logout'];
const uiTranslations = {
 hi: ['होम','परिचय','शिक्षा','प्रवेश','कार्यक्रम','अनुसंधान','संपर्क','लॉग इन','पंजीकरण','पासवर्ड','जारी रखें','खाता बनाएँ','शुल्क','छात्रवृत्ति','पात्रता','छात्र जीवन','अंतरराष्ट्रीय','खोज','भाषा','दस्तावेज़','सूचनाएँ','आवेदन करें','लॉग आउट'],
 es: ['Inicio','Acerca de','Estudios','Admisiones','Programas','Investigación','Contacto','Iniciar sesión','Registrarse','Contraseña','Continuar','Crear cuenta','Tasas','Becas','Elegibilidad','Vida estudiantil','Internacional','Buscar','Idioma','Documentos','Notificaciones','Solicitar ahora','Cerrar sesión'],
 fr: ['Accueil','À propos','Études','Admissions','Programmes','Recherche','Contact','Connexion','Inscription','Mot de passe','Continuer','Créer un compte','Frais','Bourses','Admissibilité','Vie étudiante','International','Rechercher','Langue','Documents','Notifications','Postuler','Déconnexion'],
 ar: ['الرئيسية','حول','الدراسة','القبول','البرامج','البحث','اتصل بنا','تسجيل الدخول','التسجيل','كلمة المرور','متابعة','إنشاء حساب','الرسوم','المنح','الأهلية','الحياة الطلابية','دولي','بحث','اللغة','الوثائق','الإشعارات','قدم الآن','خروج'],
 zh: ['首页','关于','学术','招生','课程','研究','联系','登录','注册','密码','继续','创建账户','学费','奖学金','资格','学生生活','国际','搜索','语言','文件','通知','立即申请','退出']
};
const localeNames = {en:'English',hi:'हिन्दी',es:'Español',fr:'Français',ar:'العربية',zh:'中文'};
let uiLocale = localStorage.getItem('arya_locale') || 'en';
if (!(uiLocale in localeNames)) uiLocale='en';
function applyLocale(){
 document.documentElement.lang=uiLocale; document.documentElement.dir=uiLocale==='ar'?'rtl':'ltr';
 const dict=uiTranslations[uiLocale]; if(!dict)return;
 // Only static interface elements, excluding dynamic portal records and input values.
 for(const el of document.querySelectorAll('nav a, header a, footer a, footer h4, label, button, h1, h2, .hero span, .eyebrow, .actions a, .locale-bar a, .skip-link')){
  if(el.children.length)continue;
  const idx=uiKeys.indexOf(el.textContent.trim()); if(idx>=0 && el.textContent.trim()!==dict[idx])el.textContent=dict[idx];
 }
}
const localeBar=document.createElement('aside'); localeBar.className='locale-bar';
const localeLabel=document.createElement('label'); localeLabel.textContent='Language / भाषा '; const localeSelect=document.createElement('select'); localeSelect.setAttribute('aria-label','Website language');
for(const [code,name] of Object.entries(localeNames)){const o=document.createElement('option');o.value=code;o.textContent=name;localeSelect.append(o);}
localeSelect.value=uiLocale; localeLabel.append(localeSelect);localeBar.append(localeLabel);const localeNote=document.createElement('small');localeNote.textContent=' Partial interface translation; other content remains in English. Demo only — use fictional data.';localeBar.append(localeNote);const securityLink=document.createElement("a");securityLink.href="#/security";securityLink.textContent="Account security";localeBar.append(securityLink);document.body.prepend(localeBar);
localeSelect.addEventListener('change',()=>{localStorage.setItem('arya_locale',localeSelect.value);location.reload();});
new MutationObserver(()=>applyLocale()).observe(app,{childList:true,subtree:true});applyLocale();

// Additional navigation and homepage vocabulary; institutional names remain unchanged.
const extraKeys=['University','Vision','Campus','Labs','University Services','Global Courses','Applicant Portal','Sign out','Explore Programmes →','Ask Arya Admission AI ✦','Build what comes next.','One campus. Many futures.','Explore our university','academic pathways','acre smart campus','digital assistance','Account security','Skip to content','Explore','Policies'];
const extraTranslations={
hi:['विश्वविद्यालय','दृष्टि','परिसर','प्रयोगशालाएँ','विश्वविद्यालय सेवाएँ','वैश्विक पाठ्यक्रम','आवेदक पोर्टल','लॉग आउट','कार्यक्रम देखें →','आर्य प्रवेश AI से पूछें ✦','भविष्य का निर्माण करें।','एक परिसर। अनेक भविष्य।','हमारे विश्वविद्यालय को जानें','शैक्षणिक मार्ग','एकड़ का स्मार्ट परिसर','डिजिटल सहायता','खाता सुरक्षा','मुख्य सामग्री पर जाएँ','जानें','नीतियाँ'],
es:['Universidad','Visión','Campus','Laboratorios','Servicios universitarios','Cursos globales','Portal de solicitantes','Cerrar sesión','Explorar programas →','Preguntar a Arya Admission AI ✦','Construye el futuro.','Un campus. Muchos futuros.','Explora nuestra universidad','itinerarios académicos','acres de campus inteligente','asistencia digital','Seguridad de la cuenta','Ir al contenido','Explorar','Políticas'],
fr:['Université','Vision','Campus','Laboratoires','Services universitaires','Cours internationaux','Portail des candidats','Déconnexion','Explorer les programmes →','Interroger Arya Admission AI ✦','Construisez votre avenir.','Un campus. Plusieurs avenirs.','Découvrez notre université','parcours académiques','acres de campus intelligent','assistance numérique','Sécurité du compte','Aller au contenu','Explorer','Politiques'],
ar:['الجامعة','الرؤية','الحرم الجامعي','المختبرات','خدمات الجامعة','الدورات العالمية','بوابة المتقدمين','تسجيل الخروج','استكشف البرامج ←','اسأل Arya Admission AI ✦','ابنِ المستقبل.','حرم واحد وآفاق متعددة.','استكشف جامعتنا','مسارات أكاديمية','فدان من الحرم الذكي','مساعدة رقمية','أمان الحساب','انتقل إلى المحتوى','استكشف','السياسات'],
zh:['大学','愿景','校园','实验室','大学服务','全球课程','申请人门户','退出登录','探索课程 →','咨询 Arya Admission AI ✦','创造未来。','一个校园，多种未来。','探索我们的大学','学术路径','英亩智慧校园','数字助手','账户安全','跳转至内容','探索','政策']};
uiKeys.push(...extraKeys);for(const code of Object.keys(extraTranslations))uiTranslations[code].push(...extraTranslations[code]);
applyLocale();

// Additional interface languages (partial translation, not content translation).
localeNames.de='Deutsch';localeNames.ja='日本語';
uiTranslations.de=['Startseite','Über uns','Studium','Zulassung','Studiengänge','Forschung','Kontakt','Anmelden','Registrieren','Passwort','Weiter','Konto erstellen','Gebühren','Stipendien','Voraussetzungen','Campusleben','International','Suche','Sprache','Dokumente','Mitteilungen','Jetzt bewerben','Abmelden','Universität','Vision','Campus','Labore','Universitätsdienste','Globale Kurse','Bewerberportal','Abmelden','Studiengänge entdecken →','Arya Admission AI fragen ✦','Gestalte die Zukunft.','Ein Campus. Viele Zukünfte.','Entdecke unsere Universität','Studienwege','Acre Smart Campus','Digitale Hilfe','Kontosicherheit','Zum Inhalt springen','Entdecken','Richtlinien'];
uiTranslations.ja=['ホーム','大学紹介','学業','入学','学位課程','研究','お問い合わせ','ログイン','登録','パスワード','続ける','アカウント作成','学費','奨学金','応募資格','学生生活','国際','検索','言語','書類','通知','今すぐ応募','ログアウト','大学','ビジョン','キャンパス','研究室','大学サービス','世界の講座','応募者ポータル','ログアウト','学位課程を探す →','Arya Admission AI に質問 ✦','未来をつくる。','一つのキャンパス、多くの未来。','大学を探る','学習経路','エーカーのスマートキャンパス','デジタル支援','アカウントの安全','本文へ移動','探す','方針'];
for(const code of ['de','ja']){const o=document.createElement('option');o.value=code;o.textContent=localeNames[code];localeSelect.append(o);}
if(['de','ja'].includes(localStorage.getItem('arya_locale'))){uiLocale=localStorage.getItem('arya_locale');localeSelect.value=uiLocale;applyLocale();}
