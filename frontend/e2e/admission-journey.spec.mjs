import { test, expect } from '@playwright/test';

const uniqueApplicant = () =>
  `e2e_${Date.now()}_${Math.random().toString(16).slice(2)}@example.com`;


/* =========================================================
   AUTH HELPER
========================================================= */

async function registerAndLogin(page) {
  const email = uniqueApplicant();

  await page.goto('/#/login');

  await page
    .getByRole('button', { name: 'Create account' })
    .click();

  await expect(
    page.getByRole('heading', {
      name: 'Create account'
    })
  ).toBeVisible();

  await page
    .locator('#name')
    .fill('Arya E2E Applicant');

  await page
    .locator('#email')
    .fill(email);

  await page
    .locator('#password')
    .fill('E2E_Test_Pass_2027!');

  await page
    .getByRole('button', { name: 'Continue' })
    .click();

  await expect(page).toHaveURL(/#\/applicant/);

  return email;
}


/* =========================================================
   E2E TEST SUITE
========================================================= */

test.describe(
  'Arya University end-to-end admission journey',
  () => {


    /* =====================================================
       1. PUBLIC WEBSITE
    ===================================================== */

    test(
      'public website navigation and branding',
      async ({ page }) => {

        await page.goto('/#/');

        await expect(page).toHaveTitle(
          /Arya University — AI-Enabled University Platform/
        );

        await expect(
          page.locator('img.logo').first()
        ).toBeVisible();

        await expect(
          page.getByText('ARYA UNIVERSITY', { exact: true }).first()
        ).toBeVisible();


        await page
          .getByRole('link', {
            name: /Explore Programmes/
          })
          .click();


        await expect(page).toHaveURL(
          /#\/programmes/
        );


        await expect(
          page.getByRole('heading', {
            name: /Programmes built for the real world/
          })
        ).toBeVisible();


        await expect(
          page.locator('#programmes .card').first()
        ).toBeVisible();

      }
    );


    test('global course discovery searches across the academic taxonomy', async ({ page }) => {
      await page.goto('/#/global-courses');
      await expect(page.getByRole('heading', { name: 'Explore knowledge without borders.' })).toBeVisible();
      await expect(page.locator('#global-course-count')).toContainText('subject families');
      await page.locator('#global-course-search').fill('Artificial Intelligence');
      await expect(page.getByRole('heading', { name: 'Artificial Intelligence' })).toBeVisible();
      await expect(
  page.locator('article.card')
    .filter({
      has: page.getByRole('heading', {
        name: 'Artificial Intelligence',
        exact: true
      })
    })
    .getByText('Subject taxonomy · not a course offering', {
      exact: true
    })
).toBeVisible();

await expect(
  page.getByText(/taxonomy entries are not course offerings/)
).toBeVisible();

await expect(
  page.getByText(/not proof of national accreditation or professional recognition/)
).toBeVisible();
    });

    test('university concept pages load on their own routes', async ({ page }) => {
      for (const [route, heading] of [
        ['vision', 'Learning without boundaries'],
        ['smart-campus', 'A connected learning environment'],
        ['technology', 'Labs for exploration and discovery'],
        ['student-life', 'Find your community'],
      ]) {
        await page.goto(`/#/${route}`);
        await expect(page.getByRole('heading', { name: heading })).toBeVisible();
      }
    });


    /* =====================================================
       2. PROGRAMME + ELIGIBILITY
    ===================================================== */

    test(
      'programme detail and eligibility journey',
      async ({ page }) => {

        await page.goto('/#/programmes');


        const firstProgramme =
          page.locator(
            '#programmes a.card'
          ).first();


        await expect(
          firstProgramme
        ).toBeVisible();


        await firstProgramme.evaluate(element => {
    element.scrollIntoView({
        block: 'center',
        inline: 'nearest',
        behavior: 'instant'
    });
});

await firstProgramme.click();


        await expect(
          page.getByText('Programme facts')
        ).toBeVisible();


        await page
          .getByRole('link', {
            name: 'Start Application'
          })
          .click();


        await expect(page).toHaveURL(
          /#\/login/
        );


        /* -----------------------------------------------
           Eligibility
        ----------------------------------------------- */

        await page.goto('/#/eligibility');


        await expect(
          page.getByRole('heading', {
            name: 'Check your eligibility.'
          })
        ).toBeVisible();


        await expect(
          page.locator('#programmeId')
        ).toBeVisible();


        await expect(
          page.locator('#qualification')
        ).toBeVisible();


        await expect(
          page.locator('#percentage')
        ).toBeVisible();


        await expect(
          page.getByRole('button', {
            name: 'Check Eligibility'
          })
        ).toBeVisible();


        /*
         * Wait for programme catalogue
         * to populate.
         *
         * We intentionally do NOT assert
         * an exact programme count because
         * the Arya University catalogue contains many
         * programmes.
         */

        await expect(
          page.locator('#programmeId option').nth(1)
        ).toBeAttached({
          timeout: 10000
        });


        await page
          .locator('#programmeId')
          .selectOption({
            index: 1
          });


        await page
          .locator('#qualification')
          .selectOption('10+2');


        await page
          .locator('#percentage')
          .fill('92');
        await page.locator('#subjects').fill('Physics, Mathematics');


        await page
          .getByRole('button', {
            name: 'Check Eligibility'
          })
          .click();


        await expect(
          page.locator(
            '#eligibilityResult .card'
          )
        ).toBeVisible();


        const eligibilityResult = page.locator('#eligibilityResult');

await expect(
  eligibilityResult.getByRole('heading', {
    name: 'You appear eligible.',
    exact: true,
    level: 2
  })
).toBeVisible();

await expect(
  eligibilityResult.getByRole('heading', {
    name: 'You do not currently meet the configured criteria.',
    exact: true
  })
).toHaveCount(0);

await expect(
  eligibilityResult
).toContainText('Policy version:');

await expect(
  eligibilityResult
).toContainText('Indicative scholarship:');

await expect(
  eligibilityResult
).toContainText('Estimated annual tuition after scholarship:');

      }
    );


    /* =====================================================
       3. AI ASSISTANT
    ===================================================== */

    
test(
  'AI assistant accepts a Hinglish query and returns a response',
  async ({ page }) => {

    await page.goto('/#/assistant');

    await expect(
      page.getByRole('heading', {
        name: 'Arya Admission AI',
        exact: true,
        level: 1
      })
    ).toBeVisible();

    const query = 'B.Tech CSE ki eligibility kya hai?';

    const input = page.locator('#chatInput');
    const language = page.locator('#chatLanguage');

    const sendButton = page.locator('#chatForm')
      .getByRole('button', {
        name: 'Send',
        exact: true
      });

    await expect(input).toBeEnabled();
    await expect(language).toBeEnabled();
    await expect(sendButton).toBeEnabled();

    await language.selectOption('hinglish');

    await expect(language).toHaveValue('hinglish');

    await input.fill(query);

    const responsePromise = page.waitForResponse(
      response =>
        new URL(response.url()).pathname.endsWith(
          '/assistant/chat'
        ) &&
        response.request().method() === 'POST',
      { timeout: 15000 }
    );

    // Verify actual user interaction.
    await sendButton.click();

    const response = await responsePromise;

    // Verify successful backend communication.
    expect(response.ok()).toBeTruthy();

    // Verify the submitted query and language.
    expect(response.request().postDataJSON()).toMatchObject({
      message: query,
      language: 'hinglish'
    });

    const data = await response.json();

    const answer =
      data.response ??
      data.answer ??
      data.message ??
      data.reply;

    // Verify a meaningful backend response.
    expect(typeof answer).toBe('string');
    expect(answer.trim().length).toBeGreaterThan(10);

    expect(answer).not.toMatch(
      /could not generate a response|service is currently unavailable/i
    );

    // Verify user message rendering.
    await expect(
      page.locator('#chat .bubble.user').last()
    ).toContainText(query);

    const assistantReply = page.locator(
      '#chat .bubble.assistant'
    ).last();

    // Verify the actual API answer is rendered.
    await expect(
      assistantReply.locator('p').first()
    ).toHaveText(answer, {
      timeout: 15000
    });

    // Verify eligibility-related content.
    await expect(assistantReply).toContainText(
      /eligib|B\.?\s*Tech|CSE|10\s*\+\s*2|qualification|percentage|योग्यता|पात्रता/i
    );

    // Ensure no error message was rendered.
    await expect(
      assistantReply.locator('.error-text')
    ).toHaveCount(0);

    // Verify loading has completed.
    await expect(assistantReply).not.toContainText(
      'Thinking...'
    );

    // Verify controls become usable again.
    await expect(input).toBeEnabled();
    await expect(language).toBeEnabled();
    await expect(sendButton).toBeEnabled();

    await expect(input).toHaveValue('');
  }
);



    /* =====================================================
       4. COMPLETE APPLICANT JOURNEY
    ===================================================== */

    test(
      'complete applicant flow: register → application → demo payment',
      async ({ page }) => {

        await registerAndLogin(page);


        /*
         * Applicant portal
         */

        await expect(
          page.getByRole('heading', {
            name: 'Your application.'
          })
        ).toBeVisible();


        /*
         * New applicant should have
         * no application initially.
         */

        await expect(
          page.getByRole('button', {
            name: 'Start an application'
          })
        ).toBeVisible();


        /*
         * Create application
         */

        await page
          .getByRole('button', {
            name: 'Start an application'
          })
          .click();


        await expect(page).toHaveURL(
          /#\/applicant/
        );


        /*
         * Wait for the application creation
         * and applicant portal refresh.
         *
         * No arbitrary sleep is used here.
         * Playwright waits for the actual UI state.
         */

        const demoPayButton =
          page.getByRole('button', {
            name: /Pay Application Fee/
          }).first();


        await expect(
          demoPayButton
        ).toBeVisible({
          timeout: 20000
        });


        /*
         * Demo payment
         */

        await demoPayButton.click();


        /*
         * Payment redirects back to
         * applicant portal.
         */

        await expect(page).toHaveURL(
          /#\/applicant/
        );


        /*
         * Verify successful demo payment.
         */

        await expect(
          page.getByText(
            'Payment completed'
          )
        ).toBeVisible({
          timeout: 15000
        });

      }
    );


    /* =====================================================
       5. AUTH PROTECTION
    ===================================================== */

    test(
      'unauthenticated applicant portal redirects to login',
      async ({ page }) => {

        await page.goto('/#/applicant');


        await expect(page).toHaveURL(
          /#\/login/
        );


        await expect(
          page.getByRole('heading', {
            name: 'Sign in'
          })
        ).toBeVisible();

      }
    );


    /* =====================================================
       6. MOBILE NAVIGATION
    ===================================================== */

    test(
      'responsive mobile navigation remains usable',
      async ({ browser }) => {

        const context =
          await browser.newContext({
            viewport: {
              width: 390,
              height: 844
            },
            isMobile: true
          });


        const page =
          await context.newPage();


        await page.goto('/#/');


        await expect(
          page.locator(
            'img.logo'
          ).first()
        ).toBeVisible();


        await page
          .locator('.hamb')
          .click();


        await expect(
          page.locator('#mobile')
        ).toHaveClass(
          /open/
        );


        await context.close();

      }
    );

  }
);
/* =========================================================
   DETAILED APPLICATION FORM — FINAL RELEASE QA
========================================================= */

async function openDetailedApplication(page, programmePattern) {
  const email = await registerAndLogin(page);

  await page.goto('/#/apply');

  const form = page.locator('#fullApplyForm');

  await expect(form).toBeVisible();

  const programme = form
    .locator('#applyProgramme option')
    .filter({ hasText: programmePattern })
    .first();

  await expect(programme).toHaveCount(1);

  const programmeId = await programme.getAttribute('value');

  expect(Number(programmeId)).toBeGreaterThan(0);

  await form
    .locator('#applyProgramme')
    .selectOption(programmeId);

  return { form, email, programmeId };
}


async function fillDetailedApplication(
  form,
  email,
  {
    qualification = '10+2',
    percentage = '95',
    subjects = 'Physics, Mathematics',
    entrance = 'JEE Main'
  } = {}
) {
  const fields = {
    full_name: 'Synthetic E2E Applicant',
    date_of_birth: '2005-01-01',
    phone: '0000000000',
    email,
    nationality: 'Indian',
    country_of_residence: 'India',
    address: 'Fictional Demo Address',
    city: 'Demo City',
    state: 'Demo State',
    pincode: '000000',
    board: 'Synthetic Examination Board',
    country_of_education: 'India',
    english_proficiency: 'Not applicable',
    passing_year: '2025',
    academic_percentage: percentage,
    entrance_exam: entrance,
    entrance_score: 'Synthetic score 95',
    subjects,
    guardian_name: 'Synthetic Guardian',
    guardian_phone: '0000000000',
    emergency_contact: '0000000000',
    additional_info: 'Automated public demo test only.'
  };

  for (const [name, value] of Object.entries(fields)) {
    await form
      .locator(`[name="${name}"]`)
      .fill(value);
  }

  await form
    .locator('[name="qualification"]')
    .selectOption(qualification);

  await form
    .locator('[name="category"]')
    .selectOption('GEN');

  await form
    .locator('[name="application_pathway"]')
    .selectOption('domestic');
}


async function submitDetailedApplication(page, form) {
  await form.locator('input[type="checkbox"]').check();

  const responsePromise = page.waitForResponse(
    response =>
      response.url().includes('/api/v1/applications') &&
      response.request().method() === 'POST'
  );

  await form
    .getByRole('button', {
      name: 'Submit application',
      exact: true
    })
    .click();

  const response = await responsePromise;

  expect(response.ok()).toBeTruthy();

  const payload = response.request().postDataJSON();
  const result = await response.json();

  expect(result.application_no).toBeTruthy();

  await expect(
    page.locator('#applyMessage .notice.success')
  ).toContainText(result.application_no);

  await expect(
    page.locator('#applyMessage .error-text')
  ).toHaveCount(0);

  return { payload, result };
}


test.describe('Detailed application form regression', () => {

  /* APP-01 — Authentication protection */

  test('APP-01 redirects unauthenticated applicant to login',
    async ({ page }) => {

      await page.goto('/#/apply');

      await expect(page).toHaveURL(/#\/login/);

      await expect(
        page.locator('#fullApplyForm')
      ).toHaveCount(0);
    }
  );


  /* APP-02 — Required fields and consent */

  test('APP-02 enforces required fields and consent',
    async ({ page }) => {

      const { form, email } =
        await openDetailedApplication(
          page,
          /Computer Science|CSE/i
        );

      const submit = form.getByRole('button', {
        name: 'Submit application',
        exact: true
      });

      const consent = form.locator(
        'input[type="checkbox"]'
      );

      expect(
        await form.evaluate(el => el.checkValidity())
      ).toBe(false);

      await submit.click();

      await expect(
        page.locator('#applyMessage .notice.success')
      ).toHaveCount(0);

      await fillDetailedApplication(form, email);

      await expect(consent).not.toBeChecked();

      expect(
        await form.evaluate(el => el.checkValidity())
      ).toBe(false);

      await submit.click();

      await expect(
        page.locator('#applyMessage .notice.success')
      ).toHaveCount(0);

      await consent.check();

      expect(
        await form.evaluate(el => el.checkValidity())
      ).toBe(true);
    }
  );


  /* APP-03 — Eligible undergraduate application */

  test('APP-03 submits eligible B.Tech application',
    async ({ page }) => {

      const { form, email, programmeId } =
        await openDetailedApplication(
          page,
          /Computer Science|CSE/i
        );

      await fillDetailedApplication(form, email);

      const { payload, result } =
        await submitDetailedApplication(page, form);

      expect(payload.programme_id)
        .toBe(Number(programmeId));

      expect(payload.academic_percentage).toBe(95);

      expect(payload.subjects).toEqual([
        'Physics',
        'Mathematics'
      ]);

      expect(payload.category).toBe('GEN');

      expect(payload.profile_data.qualification)
        .toBe('10+2');

      expect(payload.profile_data.entrance_exam)
        .toBe('JEE Main');

      expect(result.application_no)
        .toMatch(/^ARYA-/);

      expect(result.scholarship_percent).toBe(50);
    }
  );


  /* APP-04 — Ineligible postgraduate application */

  test('APP-04 ineligible MBA applicant receives zero scholarship',
    async ({ page }) => {

      const { form, email } =
        await openDetailedApplication(
          page,
          /\bMBA\b|Master of Business Administration/i
        );

      await fillDetailedApplication(form, email, {
        qualification: '10+2',
        percentage: '95',
        subjects: 'Commerce',
        entrance: 'Merit'
      });

      const { payload, result } =
        await submitDetailedApplication(page, form);

      expect(payload.profile_data.qualification)
        .toBe('10+2');

      expect(payload.academic_percentage).toBe(95);

      expect(result.scholarship_percent).toBe(0);

      expect(result.application_no).toBeTruthy();
    }
  );


  /* APP-05 — Complete profile payload */

  test('APP-05 transmits academic and applicant profile correctly',
    async ({ page }) => {

      const { form, email } =
        await openDetailedApplication(
          page,
          /Computer Science|CSE/i
        );

      await fillDetailedApplication(form, email);

      const { payload } =
        await submitDetailedApplication(page, form);

      expect(payload.profile_data).toMatchObject({
        full_name: 'Synthetic E2E Applicant',
        email,
        date_of_birth: '2005-01-01',
        phone: '0000000000',
        qualification: '10+2',
        board: 'Synthetic Examination Board',
        passing_year: '2025',
        entrance_exam: 'JEE Main',
        entrance_score: 'Synthetic score 95',
        application_pathway: 'domestic',
        guardian_name: 'Synthetic Guardian',
        guardian_phone: '0000000000',
        additional_info: 'Automated public demo test only.'
      });

      expect(payload.profile_data)
        .not.toHaveProperty('programme_id');

      expect(payload.profile_data)
        .not.toHaveProperty('academic_percentage');

      expect(payload.profile_data)
        .not.toHaveProperty('subjects');

      expect(payload.profile_data)
        .not.toHaveProperty('category');
    }
  );


  /* APP-06 — Privacy and transparency */

  test('APP-06 displays privacy and submission disclaimers',
    async ({ page }) => {

      const { form, email } =
        await openDetailedApplication(
          page,
          /Computer Science|CSE/i
        );

      await expect(
        page.getByText(
          /Use synthetic applicant information only/
        )
      ).toBeVisible();

      await expect(
        page.getByText(
          /Do not enter real personal, academic or confidential information/
        )
      ).toBeVisible();

      await expect(
        form.getByText(
          /Examination evidence requires separate verification/
        )
      ).toBeVisible();

      await expect(
        form.getByText(
          'Scores are recorded but not independently verified by this demonstration.'
        )
      ).toBeVisible();

      await fillDetailedApplication(form, email);

      const { result } =
        await submitDetailedApplication(page, form);

      const message = page.locator('#applyMessage');

      await expect(
        message.locator('.notice.success')
      ).toHaveText(
        `Application ${result.application_no} created successfully.`
      );

      await expect(message).toContainText(
        'Application submission does not confirm eligibility, admission or a scholarship award.'
      );

      await expect(message).toContainText(
        'Academic qualifications and entrance examination evidence remain subject to verification.'
      );

      await expect(
        message.getByRole('link', {
          name: 'View applicant portal'
        })
      ).toBeVisible();
    }
  );

});