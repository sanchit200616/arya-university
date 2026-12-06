
import { test, expect } from '@playwright/test';


// =========================================================
// SHARED ELIGIBILITY HELPER
// =========================================================

async function checkEligibility(page, {
  programme = 'CSE',
  qualification = '10+2',
  percentage = 95,
  subjects = 'Physics, Mathematics',
  entrance = 'JEE Main'
} = {}) {

  await page.goto('/#/eligibility');

  await expect(
    page.getByRole('heading', {
      name: 'Check your eligibility.',
      exact: true
    })
  ).toBeVisible();

  const programmeSelect = page.locator('#programmeId');

  const pattern = programme === 'MBA'
    ? /MBA|Master of Business Administration/i
    : /CSE|Computer Science/i;

  const option = programmeSelect
    .locator('option')
    .filter({ hasText: pattern })
    .first();

  await expect(option).toBeAttached({
    timeout: 10000
  });

  const programmeId = await option.getAttribute('value');

  expect(Number(programmeId)).toBeGreaterThan(0);

  await programmeSelect.selectOption(programmeId);

  await page.locator('#qualification')
    .selectOption(qualification);

  await page.locator('#percentage')
    .fill(String(percentage));

  await page.locator('#subjects')
    .fill(subjects);

  await page.locator('#entrance')
    .fill(entrance);

  const responsePromise = page.waitForResponse(
    response =>
      new URL(response.url()).pathname.endsWith(
        '/eligibility/check'
      ) &&
      response.request().method() === 'POST',
    { timeout: 15000 }
  );

  await page.getByRole('button', {
    name: 'Check Eligibility',
    exact: true
  }).click();

  const response = await responsePromise;

  expect(response.ok()).toBeTruthy();

  expect(
    response.request().postDataJSON()
  ).toMatchObject({
    programme_id: Number(programmeId),
    qualification,
    percentage,
    subjects: subjects.split(',')
      .map(x => x.trim())
      .filter(Boolean),
    entrance_exam: entrance || null
  });

  const data = await response.json();

  expect(typeof data.eligible).toBe('boolean');

  const result = page.locator('#eligibilityResult');

  await expect(
    result.locator('.card')
  ).toBeVisible();

  await expect(result).toContainText(
    'Policy version:'
  );

  await expect(result).toContainText(
    'Assessment status:'
  );

  await expect(result).toContainText(
    'Qualification status:'
  );

  await expect(result).toContainText(
    'Entrance examination status:'
  );

  return { data, result };
}


// =========================================================
// SHARED RESULT ASSERTIONS
// =========================================================

async function expectEligible(result) {

  await expect(
    result.getByRole('heading', {
      name: 'You appear eligible.',
      exact: true,
      level: 2
    })
  ).toBeVisible();

  await expect(
    result.getByRole('heading', {
      name: 'You do not currently meet the configured criteria.',
      exact: true
    })
  ).toHaveCount(0);

  await expect(result).toContainText(
    'Preliminary assessment'
  );

  await expect(result).toContainText(
  'does not confirm admission or a scholarship award'
);
}


async function expectIneligible(result) {

  await expect(
    result.getByRole('heading', {
      name: 'You do not currently meet the configured criteria.',
      exact: true,
      level: 2
    })
  ).toBeVisible();

  await expect(
    result.getByRole('heading', {
      name: 'You appear eligible.',
      exact: true
    })
  ).toHaveCount(0);

  await expect(result).toContainText(
    'Requirements not met'
  );

  await expect(result).toContainText(
    /Indicative scholarship:\s*0%/
  );
}


// =========================================================
// TEST SUITE
// =========================================================

test.describe('Arya University eligibility upgrade', () => {

  // TEST 01: Valid B.Tech assessment

  test('valid BTech profile receives preliminary assessment',
    async ({ page }) => {

      const { data, result } = await checkEligibility(page);

      expect(data.eligible).toBe(true);
      expect(data.assessment_status).toBe('PRELIMINARY');
      expect(data.qualification_status).toBe('PASSED');
      expect(data.entrance_status).toBe('UNVERIFIED');

      expect(data.scholarship_percent).toBe(50);
      expect(data.annual_payable_tuition).toBe(112500);

      await expectEligible(result);

      await expect(result).toContainText(
        /Indicative scholarship:\s*50%/
      );

      await expect(result).toContainText(
        'Verification pending'
      );

      await expect(result).toContainText(
        'remain unverified'
      );
    }
  );


  // TEST 02: Negative B.Tech assessment

  test('insufficient marks and subjects produce ineligible result',
    async ({ page }) => {

      const { data, result } = await checkEligibility(page, {
        percentage: 40,
        subjects: 'Biology'
      });

      expect(data.eligible).toBe(false);
      expect(data.assessment_status).toBe('INELIGIBLE');
      expect(data.scholarship_percent).toBe(0);
      expect(data.annual_payable_tuition).toBe(225000);

      expect(data.checks).toEqual(
        expect.arrayContaining([
          expect.objectContaining({
            rule: 'Minimum aggregate',
            status: 'FAILED'
          }),
          expect.objectContaining({
            rule: 'Mandatory subjects',
            status: 'FAILED'
          })
        ])
      );

      await expectIneligible(result);
    }
  );


  // TEST 03: MBA qualification rejection

  test('MBA rejects class 12 qualification',
    async ({ page }) => {

      const { data, result } = await checkEligibility(page, {
        programme: 'MBA',
        qualification: '10+2',
        percentage: 99,
        subjects: '',
        entrance: 'Merit'
      });

      expect(data.eligible).toBe(false);
      expect(data.qualification_status).toBe('FAILED');
      expect(data.scholarship_percent).toBe(0);

      await expectIneligible(result);

      await expect(result).toContainText(
        'The supplied qualification does not meet'
      );
    }
  );


  // TEST 04: MBA valid qualification

  test('MBA accepts graduation as preliminary eligibility',
    async ({ page }) => {

      const { data, result } = await checkEligibility(page, {
        programme: 'MBA',
        qualification: 'graduation',
        percentage: 85,
        subjects: '',
        entrance: 'Merit'
      });

      expect(data.eligible).toBe(true);
      expect(data.qualification_status).toBe('PASSED');
      expect(data.assessment_status).toBe('PRELIMINARY');
      expect(data.entrance_status).toBe('UNVERIFIED');

      await expectEligible(result);
    }
  );


  // TEST 05: Equivalent qualification

  test('equivalent qualification requires documentary verification',
    async ({ page }) => {

      const { data, result } = await checkEligibility(page, {
        qualification: 'equivalent'
      });

      expect(data.eligible).toBe(true);
      expect(data.qualification_status).toBe('UNVERIFIED');
      expect(data.assessment_status).toBe('PRELIMINARY');

      await expectEligible(result);

      await expect(result).toContainText(
        'Qualification equivalence requires documentary verification'
      );
    }
  );


  // TEST 06: Missing qualification

  test('missing qualification remains preliminary with warning',
    async ({ page }) => {

      const { data, result } = await checkEligibility(page, {
        qualification: '',
        percentage: 85,
        entrance: ''
      });

      expect(data.eligible).toBe(true);
      expect(data.qualification_status).toBe('NOT_PROVIDED');
      expect(data.entrance_status).toBe('NOT_PROVIDED');
      expect(data.assessment_status).toBe('PRELIMINARY');

      await expectEligible(result);

      await expect(result).toContainText(
        'Academic qualification was not supplied'
      );

      await expect(result).toContainText(
        'Entrance examination information was not supplied'
      );
    }
  );


  // TEST 07: Invalid entrance route

  test('incorrect entrance route prevents eligibility and scholarship',
    async ({ page }) => {

      const { data, result } = await checkEligibility(page, {
        percentage: 99,
        entrance: 'CLAT'
      });

      expect(data.eligible).toBe(false);
      expect(data.entrance_status).toBe('FAILED');
      expect(data.scholarship_percent).toBe(0);
      expect(data.annual_payable_tuition).toBe(225000);

      await expectIneligible(result);

      await expect(result).toContainText(
        'does not match a configured admission route'
      );
    }
  );


  // TEST 08: Second scholarship tier

  test('90 percent profile receives 25 percent indicative scholarship',
    async ({ page }) => {

      const { data, result } = await checkEligibility(page, {
        percentage: 90
      });

      expect(data.eligible).toBe(true);
      expect(data.scholarship_percent).toBe(25);
      expect(data.annual_payable_tuition).toBe(168750);

      await expectEligible(result);

      await expect(result).toContainText(
        /Indicative scholarship:\s*25%/
      );
    }
  );

});
