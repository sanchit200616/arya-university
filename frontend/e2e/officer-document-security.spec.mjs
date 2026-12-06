
import { test, expect } from '@playwright/test';

/* =========================================================
   ARYA UNIVERSITY — OFFICER DOCUMENT SECURITY TESTS

   Synthetic browser fixtures only.
   No real credentials or malware scanner.
========================================================= */

const docs = [
  [1, 'CLEAN', 'Scan passed'],
  [2, 'NOT_SCANNED', 'Awaiting malware scan'],
  [3, 'ERROR', 'Malware scan failed'],
  [4, 'INFECTED', 'Unsafe document'],
  [5, 'UNKNOWN', 'Scan status unavailable'],
  [6, undefined, 'Scan status unavailable'],
  [7, 'UNRECOGNIZED', 'Scan status unavailable'],
].map(([id, scan_status, label]) => ({
  id,
  scan_status,
  label,
  application_id: id,
  application_no: `ARYA-TEST-${id}`,
  applicant_name: 'Synthetic Applicant',
  filename: `demo-${id}.txt`,
  verification_status: 'PENDING',
  created_at: '2026-01-01T00:00:00Z'
}));


/* =========================================================
   AUTHENTICATION AND MOCK API SETUP
========================================================= */

async function openQueue(page, review) {

  const calls = [];

  await page.addInitScript(() => {

    const payload = btoa(JSON.stringify({
      sub: '1',
      role: 'officer',
      exp: 4102444800
    }));

    localStorage.setItem(
      'arya_university_token',
      `eyJhbGciOiJIUzI1NiJ9.${payload}.synthetic-test-signature`
    );

    localStorage.setItem(
      'arya_locale',
      'en'
    );

  });


  await page.route('**/api/v1/**', async route => {

    const request = route.request();

    const url = new URL(request.url());

    const path = url.pathname.replace(
      /^.*\/api\/v1/,
      ''
    );

    const headers = {
      'access-control-allow-origin': '*',
      'access-control-allow-headers': '*',
      'access-control-allow-methods':
        'GET,PATCH,OPTIONS'
    };


    const reply = (json, status = 200) =>
      route.fulfill({
        status,
        headers,
        json
      });


    if (request.method() === 'OPTIONS') {

      return route.fulfill({
        status: 204,
        headers
      });

    }


    /* Officer dashboard */

    if (path === '/officer/dashboard') {

      return reply({});

    }


    /* Officer application listing */

    if (path === '/officer/applications') {

      return reply([]);

    }


    /* Document review queue */

    if (path === '/officer/documents') {

      return reply(
        docs.map(({ label, ...doc }) => doc)
      );

    }


    /* Document review operation */

    if (
      /^\/officer\/documents\/\d+\/review$/.test(path) &&
      request.method() === 'PATCH'
    ) {

      calls.push({
        path,
        status: url.searchParams.get('status')
      });


      if (review) {

        return review(reply);

      }


      return reply({
        verification_status:
          url.searchParams.get('status')
      });

    }


    /* Synthetic officer identity */

    if (
      path === '/auth/me' ||
      path === '/me'
    ) {

      return reply({
        id: 1,
        role: 'officer',
        full_name: 'Synthetic Officer',
        email: 'officer@example.com'
      });

    }


    return reply({
      detail: 'Unexpected mocked API endpoint'
    }, 404);

  });


  await page.goto('/#/officer');


  await expect(
    page.getByRole('heading', {
      name: 'Document review queue',
      exact: true
    })
  ).toBeVisible();


  return calls;

}


/* =========================================================
   LOCATOR HELPERS
========================================================= */

const row = (page, id) =>
  page.getByRole('row').filter({
    has: page.getByText(
      `demo-${id}.txt`,
      { exact: true }
    )
  });


const select = (page, id) =>
  row(page, id).getByRole('combobox', {
    name: 'Document review status'
  });


const save = (page, id) =>
  row(page, id).getByRole('button', {
    name: /Save|Saving/
  });


/* =========================================================
   VERIFICATION RESTRICTION HELPER
========================================================= */

async function blocked(page, id) {

  const control = select(page, id);


  await expect(
    control.locator('option[value="VERIFIED"]')
  ).toBeDisabled();


  await expect(
    control.locator('option[value="PENDING"]')
  ).toBeEnabled();


  await expect(
    control.locator('option[value="REJECTED"]')
  ).toBeEnabled();


  await expect(
    row(page, id)
  ).toContainText(
    'Verification requires a successful malware scan.'
  );

}


/* =========================================================
   OFF-01 — MALWARE SCAN STATUS VISIBILITY
========================================================= */

test(
  'OFF-01 displays malware scan states and authenticity disclaimer',
  async ({ page }) => {

    await openQueue(page);


    for (const doc of docs) {

      await expect(
        row(page, doc.id)
      ).toContainText(doc.label);

    }


    await expect(
      page.getByText(
        /A\s+successful\s+scan\s+does\s+not\s+establish\s+document\s+authenticity/
      )
    ).toBeVisible();

  }
);


/* =========================================================
   OFF-02 — CLEAN DOCUMENT VERIFICATION
========================================================= */

test(
  'OFF-02 permits clean document verification',
  async ({ page }) => {

    const calls = await openQueue(page);


    await expect(
      select(page, 1)
        .locator('option[value="VERIFIED"]')
    ).toBeEnabled();


    await select(page, 1)
      .selectOption('VERIFIED');


    await save(page, 1).click();


    await expect(
      row(page, 1).getByRole('button', {
        name: 'Saved',
        exact: true
      })
    ).toBeVisible();


    expect(calls).toEqual([
      {
        path: '/officer/documents/1/review',
        status: 'VERIFIED'
      }
    ]);

  }
);


/* =========================================================
   OFF-03 — UNSCANNED DOCUMENT
   OFF-04 — SCANNER ERROR
   OFF-05 — INFECTED DOCUMENT
========================================================= */

for (const [id, name] of [

  [2, 'OFF-03 unscanned'],
  [3, 'OFF-04 scanner error'],
  [4, 'OFF-05 infected']

]) {

  test(
    `${name} blocks verification`,
    async ({ page }) => {

      const calls = await openQueue(page);


      await blocked(page, id);


      expect(calls).toHaveLength(0);

    }
  );

}


/* =========================================================
   OFF-06 — UNKNOWN, MISSING AND UNEXPECTED SCAN STATUS
========================================================= */

test(
  'OFF-06 unknown, missing and unexpected scan states fail closed',
  async ({ page }) => {

    const calls = await openQueue(page);


    for (const id of [5, 6, 7]) {

      await blocked(page, id);

    }


    /*
     * Rejection must remain available
     * even when verification is blocked.
     */

    await select(page, 6)
      .selectOption('REJECTED');


    await save(page, 6).click();


    await expect(
      row(page, 6).getByRole('button', {
        name: 'Saved',
        exact: true
      })
    ).toBeVisible();


    expect(calls).toEqual([
      {
        path: '/officer/documents/6/review',
        status: 'REJECTED'
      }
    ]);

  }
);


/* =========================================================
   OFF-07 — DUPLICATE REVIEW SUBMISSION PREVENTION
========================================================= */

test(
  'OFF-07 disables review controls during an in-flight request',
  async ({ page }) => {

    let release;


    const gate = new Promise(resolve => {

      release = resolve;

    });


    const calls = await openQueue(
      page,
      async reply => {

        await gate;

        return reply({
          verification_status: 'VERIFIED'
        });

      }
    );


    try {

      await select(page, 1)
        .selectOption('VERIFIED');


      await save(page, 1).click();


      const pending = row(page, 1)
        .getByRole('button', {
          name: 'Saving...',
          exact: true
        });


      await expect(pending)
        .toBeDisabled();


      await expect(select(page, 1))
        .toBeDisabled();


      /*
       * Attempt a second click while
       * the first request is pending.
       */

      await pending.evaluate(
        button => button.click()
      );


      await expect.poll(
        () => calls.length
      ).toBe(1);


    } finally {

      release();

    }


    await expect(
      row(page, 1).getByRole('button', {
        name: 'Saved',
        exact: true
      })
    ).toBeEnabled();


    await expect(
      select(page, 1)
    ).toBeEnabled();


    expect(calls).toHaveLength(1);

  }
);


/* =========================================================
   OFF-08 — API FAILURE AND CONTROL RESTORATION
========================================================= */

test(
  'OFF-08 reports failed review and restores controls',
  async ({ page }) => {

    const calls = await openQueue(
      page,
      reply => reply({

        detail:
          'Document verification requires a successful malware scan'

      }, 409)
    );


    await select(page, 1)
      .selectOption('VERIFIED');


    const dialogPromise =
      page.waitForEvent('dialog');


    const clickPromise =
      save(page, 1).click();


    const dialog = await dialogPromise;


    const message = dialog.message();


    await dialog.accept();


    await clickPromise;


    expect(message.length)
      .toBeGreaterThan(0);


    await expect(
      row(page, 1).getByRole('button', {
        name: 'Save',
        exact: true
      })
    ).toBeEnabled();


    await expect(
      select(page, 1)
    ).toBeEnabled();


    /*
     * A failed request must never display
     * a false successful save state.
     */

    await expect(
      row(page, 1).getByRole('button', {
        name: 'Saved',
        exact: true
      })
    ).toHaveCount(0);


    expect(calls).toHaveLength(1);

  }
);
