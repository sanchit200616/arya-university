/* =========================================================
   ELIGIBILITY
========================================================= */

function eligibility() {

  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          ELIGIBILITY CHECKER
        </div>


        <h1 class="title">
          Check your eligibility.
        </h1>


        
        <p class="muted">
          Enter your academic details for a preliminary
          eligibility assessment using Arya University's
          fictional demonstration admission rules.
          Final admission and scholarship decisions
          require separate verification.
        </p>



        <div class="card form">

          <form id="eligibilityForm">


            <label for="programmeId">
              Programme
            </label>

            <select
              id="programmeId"
              required
            >

              <option value="">
                Select programme
              </option>

            </select>


            <label for="qualification">
              Highest qualification
            </label>

            <select
              id="qualification"
              
            >

              <option value="">
                Not provided — preliminary assessment
              </option>

              
              <option value="10+2">
                10+2 / Senior Secondary
              </option>

              <option value="equivalent">
                Recognized equivalent qualification
                (verification required)
              </option>

              <option value="diploma">
                Diploma
              </option>

              <option value="graduation">
                Graduation
              </option>

              <option value="post_graduation">
                Post Graduation
              </option>


            </select>


            <label for="percentage">
              Aggregate percentage
            </label>

            <input
              id="percentage"
              type="number"
              min="0"
              max="100"
              step="0.01"
              required
            >


            <label for="subjects">Subjects studied (comma separated)</label>
            <input id="subjects" placeholder="Physics, Mathematics, Chemistry">

            <label for="category">Applicant category</label>
            <select id="category"><option value="GEN">General</option><option value="OBC-NCL">OBC-NCL</option><option value="SC">SC</option><option value="ST">ST</option></select>

            
            <label for="entrance">
              Entrance examination / admission route
            </label>

            <input
              id="entrance"
              maxlength="255"
              placeholder="JEE Main / AUEE / Merit / Optional"
            >

            <p class="muted">
              Enter an applicable admission route.
              Examination results and supporting evidence
              require separate verification.
            </p>


            <div id="eligibilityMsg"></div>


            <button
              class="btn primary"
              type="submit"
            >
              Check Eligibility
            </button>


          </form>

        </div>


        <div
          id="eligibilityResult"
          style="margin-top:24px"
        ></div>


      </div>

    </section>

  `);


  const programmeSelect =
    document.getElementById(
      'programmeId'
    );


  const form =
    document.getElementById(
      'eligibilityForm'
    );


  const result =
    document.getElementById(
      'eligibilityResult'
    );


  const message =
    document.getElementById(
      'eligibilityMsg'
    );


  if (
    !programmeSelect ||
    !form ||
    !result ||
    !message
  ) {
    return;
  }


  /*
   * Load programme catalogue.
   */

  api('/programmes')
    .then(data => {

      const list =
        Array.isArray(data)
          ? data
          : (
              Array.isArray(data?.items)
                ? data.items
                : (
                    Array.isArray(data?.data)
                      ? data.data
                      : []
                  )
            );


      programmeSelect.innerHTML = `

        <option value="">
          Select programme
        </option>

        ${
          list
            .map(
              p => `

                <option
                  value="${esc(p?.id)}"
                >
                  ${esc(
                    p?.name ||
                    `Programme ${p?.id}`
                  )}
                </option>

              `
            )
            .join('')
        }

      `;

    })
    .catch(error => {

      message.innerHTML = `

        <div class="notice error">

          ${esc(
            error?.message ||
            'Unable to load programmes.'
          )}

        </div>

      `;

    });


  form.onsubmit =
    async event => {

      event.preventDefault();


      result.innerHTML = '';

      message.innerHTML = '';


      const programme_id =
        Number(
          programmeSelect.value
        );


      const qualification =
        document.getElementById(
          'qualification'
        ).value;


      const percentage =
        Number(
          document.getElementById(
            'percentage'
          ).value
        );


      const entrance =
        document.getElementById(
          'entrance'
        ).value.trim();


      try {

        const response =
          await api(
            '/eligibility/check',
            {
              method: 'POST',

              body:
                JSON.stringify({
                  programme_id,
                  qualification,
                  percentage,
                  subjects: document.getElementById('subjects').value.split(',').map(x=>x.trim()).filter(Boolean),
                  category: document.getElementById('category').value,
                  entrance_exam: entrance || null
                })
            }
          );


       
        if (typeof response?.eligible !== 'boolean') {
          throw new Error(
            'Invalid eligibility response received from the server.'
          );
        }

        const eligible = response.eligible;

        const checks = Array.isArray(response.checks)
          ? response.checks
          : [];

        const warnings = Array.isArray(response.warnings)
          ? response.warnings
          : [];

        const statusLabels = {
          PASSED: 'Meets configured requirement',
          FAILED: 'Does not meet requirement',
          PRELIMINARY: 'Preliminary assessment',
          INELIGIBLE: 'Requirements not met',
          NOT_PROVIDED: 'Information not provided',
          NOT_CONFIGURED: 'Requirement not configured',
          UNVERIFIED: 'Verification pending'
        };

        const displayStatus = status =>
          statusLabels[status] || 'Unknown status';

        result.innerHTML = `
          <div class="card">

            <span class="tag">
              Eligibility Result
            </span>

            <h2>
              ${eligible
                ? 'You appear eligible.'
                : 'You do not currently meet the configured criteria.'}
            </h2>

            <div class="notice">
              This is a demonstration assessment based on
              self-reported information. It does not confirm
              admission or a scholarship award.
            </div>

            <p class="muted">
              Policy version:
              ${esc(response.policy_version ?? '—')}
            </p>

            <h3>Assessment summary</h3>

            <ul>
              <li>
                <strong>Assessment status:</strong>
                ${esc(displayStatus(response.assessment_status))}
              </li>

              <li>
                <strong>Qualification status:</strong>
                ${esc(displayStatus(response.qualification_status))}
              </li>

              <li>
                <strong>Entrance examination status:</strong>
                ${esc(displayStatus(response.entrance_status))}
              </li>
            </ul>

            <h3>Eligibility requirements</h3>

            <ul>
              ${checks.map(check => `
                <li>
                  <strong>${esc(check.rule)}:</strong>
                  ${esc(displayStatus(check.status))}
                  — required
                  ${esc(JSON.stringify(check.required ?? 'Not specified'))};
                  your input
                  ${esc(JSON.stringify(check.actual ?? 'Not provided'))}
                </li>
              `).join('')}
            </ul>

            ${warnings.length ? `
              <div class="notice">
                <h3>Important information</h3>
                <ul>
                  ${warnings.map(warning => `
                    <li>${esc(warning)}</li>
                  `).join('')}
                </ul>
              </div>
            ` : ''}

            <h3>Estimated financial information</h3>

            <p>
              Indicative scholarship:
              ${esc(response.scholarship_percent ?? 0)}%
            </p>

            <p>
              Estimated annual tuition after scholarship:
              ₹${formatINR(response.annual_payable_tuition ?? 0)}
            </p>

            <p class="muted">
              Scholarship estimates and tuition calculations
              remain subject to verification and configured
              demonstration policies.
            </p>

            ${response.explanation ? `
              <p>${esc(response.explanation)}</p>
            ` : ''}

          </div>
        `;
 
      } catch (error) {

        message.innerHTML = `

          <div class="notice error">

            ${esc(
              error?.message ||
              'Eligibility check failed.'
            )}

          </div>

        `;

      }

    };

}


/* =========================================================
   ENQUIRY
========================================================= */

function enquiry() {

  layout(`

    <section class="section">

      <div class="wrap">

        <div class="card form">

          <div class="eyebrow">
            ENQUIRY
          </div>


          <h1 class="title">
            Talk to Arya University.
          </h1>


          <form id="enquiryForm">


            <label for="enquiryName">
              Name
            </label>

            <input
              id="enquiryName"
              required
            >


            <label for="enquiryEmail">
              Email
            </label>

            <input
              id="enquiryEmail"
              type="email"
              required
            >


            <label for="enquiryPhone">
              Phone
            </label>

            <input
              id="enquiryPhone"
              type="tel"
            >


            <label for="enquiryMessage">
              Message
            </label>

            <textarea
              id="enquiryMessage"
              rows="6"
              required
            ></textarea>


            <div id="enquiryResult"></div>


            <button
              class="btn primary"
              type="submit"
            >
              Submit Enquiry
            </button>


          </form>

        </div>

      </div>

    </section>

  `);


  const form =
    document.getElementById(
      'enquiryForm'
    );


  const result =
    document.getElementById(
      'enquiryResult'
    );


  if (!form || !result) {
    return;
  }


  form.onsubmit =
    async event => {

      event.preventDefault();


      result.innerHTML = '';


      try {

        await api(
          '/enquiries',
          {
            method: 'POST',

            body:
              JSON.stringify({

                name:
                  document
                    .getElementById(
                      'enquiryName'
                    )
                    .value
                    .trim(),

                email:
                  document
                    .getElementById(
                      'enquiryEmail'
                    )
                    .value
                    .trim(),

                phone:
                  document
                    .getElementById(
                      'enquiryPhone'
                    )
                    .value
                    .trim() ||
                  null,

                message:
                  document
                    .getElementById(
                      'enquiryMessage'
                    )
                    .value
                    .trim()

              })
          }
        );


        result.innerHTML = `

          <div class="notice success">

            Your enquiry has been submitted successfully.

          </div>

        `;


        form.reset();


      } catch (error) {

        result.innerHTML = `

          <div class="notice error">

            ${esc(
              error?.message ||
              'Unable to submit enquiry.'
            )}

          </div>

        `;

      }

    };

}


/* =========================================================
   CONTACT
========================================================= */

function contact() {

  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          CONTACT
        </div>


        <h1 class="title">
          Connect with Arya University.
        </h1>


        <div class="grid cards">


          <article class="card">

            <h3>
              Admissions Office
            </h3>

            <p>
              For programme discovery, eligibility,
              applications and admission assistance.
            </p>

            <a href="#/enquiry">
              Send an enquiry →
            </a>

          </article>


          <article class="card">

            <h3>
              Campus
            </h3>

            <p>
              Arya University campus,
              admissions and student services.
            </p>

          </article>


          <article class="card">

            <h3>
              Digital Support
            </h3>

            <p>
              Use Arya Admission AI for
              instant admission guidance.
            </p>

            <a href="#/assistant">
              Ask Arya Admission AI →
            </a>

          </article>


        </div>

      </div>

    </section>

  `);

}


/* =========================================================
   SCHOLARSHIPS
========================================================= */

function scholarships() {

  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          FINANCIAL SUPPORT
        </div>


        <h1 class="title">
          Scholarships & financial assistance.
        </h1>


        <div class="grid cards">


          <article class="card">

            <h3>
              Merit Scholarships
            </h3>

            <p>
              Academic-performance based assistance
              subject to the configured university
              scholarship rules.
            </p>

          </article>


          <article class="card">

            <h3>
              Entrance Performance
            </h3>

            <p>
              Scholarships may be associated with
              qualifying entrance performance.
            </p>

          </article>


          <article class="card">

            <h3>
              Need-based Support
            </h3>

            <p>
              Financial assistance may be available
              for eligible applicants under university
              policy.
            </p>

          </article>


          <article class="card">

            <h3>
              Sports & Achievement
            </h3>

            <p>
              Special consideration may be available
              for recognised achievements.
            </p>

          </article>


        </div>


        <div
          class="notice"
          style="margin-top:24px"
        >

          Scholarship availability and final awards
          are subject to university policy and
          verification.

        </div>

      </div>

    </section>

  `);

}


/* =========================================================
   FEES
========================================================= */

async function fees() {

  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          FEES
        </div>


        <h1 class="title">
          Programme fee information.
        </h1>


        <div
          id="feesList"
          class="grid cards"
        >

          <div class="card">
            Loading…
          </div>

        </div>

      </div>

    </section>

  `);


  const container =
    document.getElementById(
      'feesList'
    );


  if (!container) {
    return;
  }


  try {

    const data =
      await api('/programmes');


    const list =
      Array.isArray(data)
        ? data
        : (
            Array.isArray(data?.items)
              ? data.items
              : (
                  Array.isArray(data?.data)
                    ? data.data
                    : []
                )
          );


    container.innerHTML =
      list
        .map(
          p => `

            <article class="card">

              <span class="tag">
                ${esc(
                  p?.degree ||
                  'Programme'
                )}
              </span>


              <h3>
                ${esc(
                  p?.name ||
                  'Programme'
                )}
              </h3>


              <p>
                Annual tuition:
              </p>


              <strong>
                ₹${formatINR(
                  p?.fee_yearly
                )}
              </strong>


              <p class="muted">
                Final payable amount depends on
                the applicable university fee
                structure, scholarship and other
                charges.
              </p>

            </article>

          `
        )
        .join('');


  } catch (error) {

    container.innerHTML = `

      <div class="card error">

        ${esc(
          error?.message ||
          'Unable to load fee information.'
        )}

      </div>

    `;

  }

}


/* =========================================================
   FACULTY
========================================================= */

async function faculty() {
  layout(`<section class="section"><div class="wrap"><div class="eyebrow">FACULTY DIRECTORY</div><h1 class="title">Academic expertise across disciplines.</h1><p class="muted">Directory entries marked as demonstration profiles are placeholders, not real employees. Replace them with verified and approved profiles before public launch.</p><div id="facultyDirectory" class="grid cards"><article class="card">Loading directory…</article></div></div></section>`);
  const root=document.getElementById('facultyDirectory');
  try { const items=await api('/faculty'); root.innerHTML=items.map(x=>`<article class="card"><span class="tag">${esc(x.school)}</span><h3>${esc(x.name)}</h3><p><strong>${esc(x.designation)}</strong></p><p>${esc(x.department)}</p><p>${esc(x.expertise)}</p><p class="muted">${esc(x.bio)}</p><span class="tag">${x.demo?'DEMO PROFILE':'VERIFIED PROFILE'}</span></article>`).join('') || '<div class="card">No profiles published.</div>'; }
  catch(e){root.innerHTML=`<div class="card error">${esc(e.message||'Unable to load faculty directory')}</div>`;}
}


/* =========================================================
   RESEARCH
========================================================= */

async function research() {
  layout(`<section class="section"><div class="wrap"><div class="eyebrow">RESEARCH & INNOVATION</div><h1 class="title">Research that crosses disciplines.</h1><p class="muted">The entries below are proposed research themes for the public demonstration. They are not claims of funded or active projects.</p><div id="researchDirectory" class="grid cards"><article class="card">Loading research themes…</article></div></div></section>`);
  const root=document.getElementById('researchDirectory');
  try { const items=await api('/research'); root.innerHTML=items.map(x=>`<article class="card"><span class="tag">${esc(x.domain)}</span><h3>${esc(x.title)}</h3><p><strong>${esc(x.centre)}</strong></p><p>${esc(x.summary)}</p><span class="tag">${esc(x.status)} · DEMO</span></article>`).join('') || '<div class="card">No research themes published.</div>'; }
  catch(e){root.innerHTML=`<div class="card error">${esc(e.message||'Unable to load research')}</div>`;}
}


/* =========================================================
   CAMPUS LIFE
========================================================= */

function campus() {

  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          CAMPUS LIFE
        </div>


        <h1 class="title">
          Learn beyond the classroom.
        </h1>


        <div class="grid cards">


          <article class="card">

            <h3>
              Clubs & Societies
            </h3>

            <p>
              Technical, cultural, entrepreneurship
              and student-led communities.
            </p>

          </article>


          <article class="card">

            <h3>
              Sports
            </h3>

            <p>
              Sports facilities and competitive
              student activities.
            </p>

          </article>


          <article class="card">

            <h3>
              Innovation
            </h3>

            <p>
              Makerspaces, startup initiatives,
              hackathons and technology communities.
            </p>

          </article>


          <article class="card">

            <h3>
              Student Support
            </h3>

            <p>
              Digital services, academic support
              and campus communities.
            </p>

          </article>


        </div>

      </div>

    </section>

  `);

}


/* =========================================================
   PLACEMENTS
========================================================= */

async function placements() {
  layout(`<section class="section"><div class="wrap"><div class="eyebrow">CAREERS & PLACEMENTS</div><h1 class="title">From classroom to career.</h1><div class="grid cards"><article class="card"><h3>Industry Exposure</h3><p>Proposed internships, projects and industry interaction.</p></article><article class="card"><h3>Career Preparation</h3><p>Career guidance, aptitude, technical interviews and professional skills.</p></article><article class="card"><h3>Entrepreneurship</h3><p>Proposed support for student ventures and innovation.</p></article></div><h2 class="mt">Published outcomes</h2><p class="muted">No verified placement statistics have been published for this demonstration. Figures are intentionally not fabricated.</p><div id="placementOutcomes" class="grid cards"><article class="card">Loading published outcomes…</article></div></div></section>`);
  const root=document.getElementById('placementOutcomes');
  try { const data=await api('/placements'); root.innerHTML=`<div class="card">${esc(data.notice||'')}</div>`+(data.items||[]).map(x=>`<article class="card"><span class="tag">${esc(x.programme_group)}</span><h3>${esc(x.metric)}</h3><p>${esc(x.value)}</p></article>`).join(''); }
  catch(e){root.innerHTML=`<div class="card error">${esc(e.message||'Unable to load placement information')}</div>`;}
}


/* =========================================================
   INTERNATIONAL
========================================================= */

function international() {

  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          INTERNATIONAL
        </div>


        <h1 class="title">
          Think globally.
        </h1>


        <p class="muted">
          International collaborations, global exposure,
          academic exchange and opportunities for
          multidisciplinary learning.
        </p>


        <div class="grid cards">


          <article class="card">

            <h3>
              Global Exchange
            </h3>

            <p>
              Academic mobility and international
              learning opportunities.
            </p>

          </article>


          <article class="card">

            <h3>
              International Students
            </h3>

            <p>
              Dedicated guidance for international
              applicants and documentation.
            </p>

          </article>


          <article class="card">

            <h3>
              Global Research
            </h3>

            <p>
              Collaborative research and
              interdisciplinary partnerships.
            </p>

          </article>


        </div>

      </div>

    </section>

  `);

}
