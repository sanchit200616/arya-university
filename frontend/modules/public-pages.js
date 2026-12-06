/* =========================================================
   HOME
========================================================= */

function home() {

  layout(`

    <main>

      <section class="hero">

        <div class="wrap">

          <div class="eyebrow">
            ARYA UNIVERSITY
          </div>


          <h1>
            Build what comes next.
          </h1>


          <p>
            A modern multidisciplinary university where
            engineering, business, law, health sciences,
            design, research and entrepreneurship converge
            with intelligent digital admissions.
          </p>


          <div class="actions">

            <a
              class="btn primary"
              href="#/programmes"
            >
              Explore Programmes →
            </a>


            <a
              class="btn light"
              href="#/assistant"
            >
              Ask Arya Admission AI ✦
            </a>

          </div>


          <div class="stats">

            <div>
              <strong>20+</strong>
              <span>
                academic pathways
              </span>
            </div>


            <div>
              <strong>100+</strong>
              <span>
                acre smart campus
              </span>
            </div>


            <div>
              <strong>24/7</strong>
              <span>
                digital assistance
              </span>
            </div>

          </div>

        </div>

      </section>


      <section class="section">

        <div class="wrap">

          <div class="eyebrow">
            Explore our university
          </div>


          <h2 class="title">
            One campus. Many futures.
          </h2>


          <div class="grid cards explore">


            <article class="card">

              <img
                src="/arya-campus-hero.png"
                alt="Arya University campus"
              >

              <h3>
                Campus & Student Life
              </h3>

              <p class="muted">
                A future-focused campus designed around
                collaboration, technology, community and
                opportunity.
              </p>

              <a href="#/about">
                Discover →
              </a>

            </article>


            <article class="card">

              <img
                src="/arya-campus-hero.png"
                alt="Arya University innovation campus"
              >

              <h3>
                AI & Innovation
              </h3>

              <p class="muted">
                AI, computing, entrepreneurship and emerging
                technologies integrated into the student
                experience.
              </p>

              <a href="#/about">
                Discover →
              </a>

            </article>


            <article class="card">

              <img
                src="/arya-campus-hero.png"
                alt="Arya University research facilities"
              >

              <h3>
                Research & Labs
              </h3>

              <p class="muted">
                Advanced laboratories, interdisciplinary
                research and industry-connected innovation.
              </p>

              <a href="#/about">
                Discover →
              </a>

            </article>


            <article class="card">

              <img
                src="/arya-campus-hero.png"
                alt="Arya University library"
              >

              <h3>
                Library & Learning
              </h3>

              <p class="muted">
                Digital resources, research databases and
                collaborative learning environments.
              </p>

              <a href="#/about">
                Discover →
              </a>

            </article>


          </div>

        </div>

      </section>


      <section class="section">

        <div class="wrap">

          <div class="grid cards">


            <article class="card">

              <h3>
                Find your programme
              </h3>

              <p class="muted">
                Engineering, management, law, health sciences,
                design, science, humanities and more.
              </p>

              <a
                class="btn dark"
                href="#/programmes"
              >
                Programme Finder
              </a>

            </article>


            <article class="card">

              <h3>
                Check eligibility
              </h3>

              <p class="muted">
                Get deterministic results from the configured
                university eligibility rules.
              </p>

              <a
                class="btn primary"
                href="#/eligibility"
              >
                Check Eligibility
              </a>

            </article>


            <article class="card">

              <h3>
                Ask Arya Admission AI
              </h3>

              <p class="muted">
                Get admission guidance in English, Hindi
                and Hinglish.
              </p>

              <a
                class="btn dark"
                href="#/assistant"
              >
                Start Conversation
              </a>

            </article>


          </div>

        </div>

      </section>

    </main>

  `);

}


/* =========================================================
   PROGRAMMES
========================================================= */

async function globalCoursesPage() {
  app.innerHTML = `
    <section class="section">
      <div class="wrap">
        <p class="eyebrow">ARYA UNIVERSITY GLOBAL ACADEMIC CATALOGUE</p>
        <h1>Explore knowledge without borders.</h1>
        <p class="lead">Discover subject areas and learning pathways across disciplines—from short courses and certificates to doctoral study and professional development.</p>
        <div class="card" style="padding:22px;margin:24px 0">
          <label for="global-course-search">Search subjects, providers or countries</label>
          <input id="global-course-search" type="search" placeholder="Try artificial intelligence, medicine, a provider or country…" style="width:100%;margin:10px 0;padding:14px;border:1px solid #ccd3df;border-radius:10px">
          <div id="global-course-count" class="muted">Loading subject families…</div>
        </div>
        <div id="global-course-results" class="grid" style="grid-template-columns:repeat(auto-fit,minmax(250px,1fr))"></div>
        <p class="muted" style="margin-top:24px">Important: taxonomy entries are not course offerings. Provider listings are separately labelled and may be unverified. A platform-reviewed provider listing is not proof of national accreditation or professional recognition. Check official regulators and receiving institutions for recognition and credit transfer.</p>
      </div>
    </section>`;
  const input=document.getElementById('global-course-search');
  const results=document.getElementById('global-course-results');
  const count=document.getElementById('global-course-count');
  let debounce;
  const load=async()=>{
    try {
      const term=encodeURIComponent(input.value.trim());
      const [data, offerings]=await Promise.all([api('/global-catalogue/courses?q='+term+'&limit=100'),api('/global-catalogue/offerings?q='+term+'&limit=100')]);
      count.textContent=`${data.total} subject families · ${offerings.total} provider listings`;
      results.innerHTML=[...data.results,...offerings.results].map(item=>{const isOffering=Boolean(item.provider_name);const courseUrl=typeof item.course_url==='string'&&item.course_url.startsWith('https://')?item.course_url:'';return `<article class="card" style="padding:20px"><p class="eyebrow">${esc(item.discipline)}</p><h3>${esc(item.title)}</h3>${isOffering?`<p><strong>${esc(item.provider_name)}</strong> · ${esc(item.country_name)} (${esc(item.country_code)})</p><p class="muted">Qualification: ${esc(item.qualification_framework||'Not supplied')} · ${esc(item.qualification_level||'Level not supplied')}</p><p class="muted">Credits: ${item.credit_value==null?'Not supplied':esc(String(item.credit_value))+' '+esc(item.credit_system)} · Duration: ${esc(item.duration||'Not supplied')}</p><p class="muted">Accreditation: ${esc(item.accreditation_status||'unverified')} — check the relevant regulator independently.</p><span class="tag">${item.verified_offering?'Provider listing reviewed':'Provider submission pending review'}</span>${courseUrl?`<p><a href="${esc(courseUrl)}" target="_blank" rel="noopener noreferrer">Provider course page</a></p>`:''}`:`<p>${esc(item.description)}</p><p class="muted">Pathways: ${esc(item.credential_pathways.slice(0,4).join(' · '))}</p><span class="tag">Subject taxonomy · not a course offering</span>`}</article>`}).join('') || '<p>No matching subject families or provider listings found.</p>';
    } catch(error) { count.textContent='Catalogue could not be loaded.'; results.innerHTML=`<p>${esc(error.message)}</p>`; }
  };
  input.addEventListener('input',()=>{clearTimeout(debounce);debounce=setTimeout(load,250);});
  await load();
}

async function programmes() {

  layout(`

    <section class="detail">

      <div class="wrap">

        <div class="eyebrow">
          ACADEMICS
        </div>


        <h1 class="title">
          Programmes built for the real world.
        </h1>


        <p>
          Explore multidisciplinary degrees and modern
          industry specialisations.
        </p>

      </div>

    </section>


    <section class="section">

      <div class="wrap">

        <div
          id="programmes"
          class="grid cards"
        >

          <div class="card">
            Loading programme catalogue…
          </div>

        </div>

      </div>

    </section>

  `);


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


    const container =
      document.getElementById(
        'programmes'
      );


    if (!container) {
      return;
    }


    container.innerHTML =
      list
        .map(programmeCard)
        .join('') ||

      `

        <div class="card">

          <h3>
            No programmes available.
          </h3>

          <p class="muted">
            Please check the programme catalogue.
          </p>

        </div>

      `;


  } catch (error) {

    const container =
      document.getElementById(
        'programmes'
      );


    if (container) {

      container.innerHTML = `

        <div class="card error">

          ${esc(
            error?.message ||
            'Unable to load programmes.'
          )}

        </div>

      `;

    }

  }

}


/* =========================================================
   PROGRAMME CARD
========================================================= */

function programmeCard(programme) {

  const specialisations =
    safeArray(
      programme?.specialisations
    );


  return `

    <a
      class="card"
      href="#/programmes/${encodeURIComponent(
        programme?.id ?? ''
      )}"
    >

      <span class="tag">
        ${esc(
          programme?.degree ||
          'Programme'
        )}
      </span>


      <h3>
        ${esc(
          programme?.name ||
          'Untitled Programme'
        )}
      </h3>


      <p class="muted">
        ${esc(
          programme?.school ||
          'Arya University'
        )}
      </p>


      <p>
        ${esc(
          specialisations
            .slice(0, 5)
            .join(' • ')
        )}
      </p>


      <strong>Annual tuition: ₹${formatINR(programme?.fee_yearly)}</strong>
      <span class="muted">Programme-specific additional charges apply</span>

    </a>

  `;

}


/* =========================================================
   PROGRAMME DETAIL
========================================================= */

async function programme(id) {

  layout(`

    <section class="detail">

      <div
        class="wrap"
        id="detail"
      >

        <div class="card">
          Loading programme…
        </div>

      </div>

    </section>

  `);


  try {

    const p =
      await api(
        '/programmes/' +
        encodeURIComponent(id)
      );


    const specialisations =
      safeArray(
        p?.specialisations
      );


    const detail =
      document.getElementById(
        'detail'
      );


    if (!detail) {
      return;
    }


    detail.innerHTML = `

      <span class="tag">
        ${esc(
          p?.degree ||
          'Programme'
        )}
      </span>


      <h1 class="title">
        ${esc(
          p?.name ||
          'Programme'
        )}
      </h1>


      <p>
        ${esc(
          p?.description ||
          'Programme details.'
        )}
      </p>


      <div class="actions">

        <a
          class="btn primary"
          href="#/login"
        >
          Start Application
        </a>

        <a
          class="btn"
          href="#/eligibility"
        >
          Check Eligibility
        </a>

      </div>

    `;


    const parent =
      detail.parentElement;


    if (!parent) {
      return;
    }


    parent.insertAdjacentHTML(
      'afterend',
      `

        <section class="section">

          <div class="wrap grid cards">


            <div class="card">

              <h3>
                Programme facts
              </h3>

              <p>
                <b>Duration:</b>
                ${esc(
                  p?.duration_years ??
                  '—'
                )}
                years
              </p>

              <p>
                <b>Intake:</b>
                ${esc(
                  p?.intake ??
                  '—'
                )}
              </p>

              <p>
                <b>Minimum aggregate:</b>
                ${esc(
                  p?.min_percentage ??
                  '—'
                )}%
              </p>

              <p>
                <b>Annual tuition:</b>
                ₹${formatINR(
                  p?.fee_yearly
                )}
              </p>
              <h4>Indicative annual fee components</h4>
              ${Object.entries(p?.fee_breakdown || {}).map(([key,value]) => `<p><b>${esc(key.replaceAll('_',' '))}:</b> ₹${formatINR(value)}</p>`).join('')}
              <p class="muted">Hostel, transport, deposits and optional services are separate. These demo figures are illustrative, not approved fee schedules.</p>

            </div>


            <div class="card">

              <h3>
                Specialisations
              </h3>

              ${
                specialisations.length

                  ? specialisations
                      .map(
                        item =>
                          `
                            <p>
                              • ${esc(item)}
                            </p>
                          `
                      )
                      .join('')

                  : `
                      <p class="muted">
                        No specialisations listed.
                      </p>
                    `
              }

            </div>


            <div class="card">

              <h3>
                Admission
              </h3>

              <p>
                ${esc(
                  p?.entrance ||
                  'Admission requirements are configured by the university.'
                )}
              </p>

              <p>
                Final eligibility is determined
                by the rule engine.
              </p>

            </div>


          </div>

        </section>

      `
    );


  } catch (error) {

    const detail =
      document.getElementById(
        'detail'
      );


    if (detail) {

      detail.innerHTML = `

        <div class="error">

          ${esc(
            error?.message ||
            'Unable to load programme.'
          )}

        </div>

      `;

    }

  }

}


/* =========================================================
   ABOUT
========================================================= */

function about() {
  layout(`<section class="section"><div class="wrap"><div class="eyebrow">ARYA UNIVERSITY</div><h1 class="title">A university built around possibility.</h1><p class="muted">Explore our vision, campus concept, technology ecosystem and student communities.</p><div class="grid cards">
  <article class="card"><span class="tag">01 · Vision</span><h2>Our vision</h2><p>Educational philosophy, interdisciplinary learning and long-term ambitions.</p><a class="btn primary" href="#/vision">Explore vision →</a></article>
  <article class="card"><span class="tag">02 · Campus</span><h2>Smart campus</h2><p>Campus concept, learning spaces, sustainability and residential life.</p><a class="btn primary" href="#/smart-campus">Explore campus →</a></article>
  <article class="card"><span class="tag">03 · Technology</span><h2>Technology & labs</h2><p>AI, robotics, advanced computing, research and innovation laboratories.</p><a class="btn primary" href="#/technology">Explore labs →</a></article>
  <article class="card"><span class="tag">04 · Community</span><h2>Student life</h2><p>Clubs, societies, events, sports, arts and student-led initiatives.</p><a class="btn primary" href="#/student-life">Explore student life →</a></article></div></div></section>`);
}
function contentPage(eyebrow,title,intro,sections) {
 layout(`<section class="section"><div class="wrap"><div class="eyebrow">${esc(eyebrow)}</div><h1 class="title">${esc(title)}</h1><p class="lead">${esc(intro)}</p><div class="content-hero"><img src="/arya-campus-hero.png" alt="${esc(title)} concept visual"></div><div class="grid cards">${sections.map(s=>`<article class="card"><span class="tag">${esc(s.tag)}</span><h2>${esc(s.title)}</h2><p>${esc(s.body)}</p></article>`).join('')}</div><div class="card mt"><p>These pages describe proposed university concepts. Facilities, partnerships, approvals and operational status must be verified before being represented as established facts.</p><a class="btn primary" href="#/admissions">Explore admissions</a></div></div></section>`);
}
function visionPage(){contentPage("OUR VISION","Learning without boundaries","Arya University aims to connect disciplines through rigorous education, applied research, responsible innovation and an inclusive student community.",[
{tag:"Purpose",title:"Interdisciplinary learning",body:"Connect engineering, sciences, health, law, business, design and humanities through shared challenges."},{tag:"Research",title:"Research with purpose",body:"Encourage evidence-led inquiry, responsible experimentation and collaboration."},{tag:"People",title:"Opportunity and inclusion",body:"Support curiosity, accessibility, integrity and lifelong learning."},{tag:"Future",title:"Responsible innovation",body:"Use technology thoughtfully, with attention to safety, privacy and sustainability."}]);}
function campusPage(){contentPage("CAMPUS EXPERIENCE","A connected learning environment","A proposed smart-campus concept bringing academic spaces, student services, recreation and sustainable infrastructure together.",[
{tag:"Learning",title:"Academic zones",body:"Flexible classrooms, collaborative study areas and interdisciplinary project spaces."},{tag:"Living",title:"Residential community",body:"Proposed hostels, dining, health and wellbeing services and accessible shared spaces."},{tag:"Sustainability",title:"Smart campus systems",body:"Concepts for energy monitoring, water stewardship, mobility and campus operations."},{tag:"Community",title:"Sports and culture",body:"Proposed sports facilities, performance spaces and outdoor recreation."}]);}
function technologyPage(){contentPage("TECHNOLOGY & INNOVATION","Labs for exploration and discovery","A proposed research and laboratory ecosystem for hands-on learning, experimentation and responsible technology development.",[
{tag:"AI",title:"AI & data science lab",body:"Machine learning, data engineering, computer vision, NLP and responsible AI."},{tag:"Engineering",title:"Robotics & embedded systems",body:"Robotics, automation, electronics, IoT, sensors and embedded computing."},{tag:"Computing",title:"Advanced computing",body:"High-performance computing, cybersecurity, cloud systems and software engineering."},{tag:"Design",title:"Digital design & fabrication",body:"CAD, 3D printing, prototyping, product design and media production."},{tag:"Research",title:"Interdisciplinary research",body:"Collaborative spaces connecting technical, scientific, social and applied research."}]);}
function studentLifePage(){contentPage("STUDENT LIFE","Find your community","Examples of possible student-led clubs and societies for a vibrant campus community.",[
{tag:"Technology",title:"Coding & open source club",body:"Hackathons, coding sessions, open-source contributions and project showcases."},{tag:"Innovation",title:"Robotics & AI society",body:"Build days, robotics challenges, AI reading groups and workshops."},{tag:"Culture",title:"Arts & cultural society",body:"Music, dance, theatre, photography, film and cultural festivals."},{tag:"Leadership",title:"Debate & Model UN",body:"Debates, public speaking, diplomacy simulations and policy discussions."},{tag:"Service",title:"Community service club",body:"Volunteering, environmental activities and community outreach."},{tag:"Sports",title:"Sports & fitness clubs",body:"Team sports, fitness sessions, tournaments and recreational activities."}]);}

/* =========================================================
   ACADEMICS
========================================================= */

function academics() {

  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          ACADEMICS
        </div>


        <h1 class="title">
          Academic excellence for the next generation.
        </h1>


        <p class="muted">
          Explore Arya University's multidisciplinary
          academic ecosystem, schools, programmes,
          research and emerging technology pathways.
        </p>


        <div class="grid cards">


          <article class="card">

            <h3>
              Engineering & Technology
            </h3>

            <p class="muted">
              AI, computer science, electronics,
              robotics, IoT, VLSI, cloud and
              emerging technology pathways.
            </p>

          </article>


          <article class="card">

            <h3>
              Management & Commerce
            </h3>

            <p class="muted">
              Business, management, finance,
              entrepreneurship and commerce pathways.
            </p>

          </article>


          <article class="card">

            <h3>
              Law
            </h3>

            <p class="muted">
              Professional legal education and
              interdisciplinary legal studies.
            </p>

          </article>


          <article class="card">

            <h3>
              Health Sciences
            </h3>

            <p class="muted">
              Health, medical and allied
              academic pathways.
            </p>

          </article>


        </div>


        <div class="actions mt">

          <a
            class="btn primary"
            href="#/programmes"
          >
            Explore Programmes
          </a>

        </div>

      </div>

    </section>

  `);

}


/* =========================================================
   ADMISSIONS
========================================================= */

function admissions() {

  const steps = [

    'Discovery & Enquiry',
    'Application Submission',
    'Eligibility & Evaluation',
    'Selection & Offer',
    'Fee Acceptance & Verification'

  ];


  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          ADMISSIONS 2027
        </div>


        <h1 class="title">
          From discovery to admission.
        </h1>


        <div class="grid cards">

          ${
            steps
              .map(
                (step, index) => `

                  <article class="card">

                    <span class="tag">
                      ${String(
                        index + 1
                      ).padStart(2, '0')}
                    </span>

                    <h3>
                      ${esc(step)}
                    </h3>

                    <p class="muted">
                      Structured workflow with
                      transparent status tracking
                      and AI-assisted guidance.
                    </p>

                  </article>

                `
              )
              .join('')
          }

        </div>


        <div class="card apply-cta" style="margin-top:24px"><h2>Ready to apply?</h2><p>Create your applicant profile and complete the application online.</p><a class="btn primary" href="#/apply">Start your application →</a><a class="btn light" href="#/applicant">View applicant portal</a></div>
        <div
          class="card"
          style="margin-top:24px"
        >

          <h3>Illustrative admissions calendar</h3>
          <p>Sample dates only. No official application deadlines or entrance-test dates have been published in this demonstration. Confirm the approved academic calendar with the admissions office before relying on any dates.</p>

        </div>


        <div
          class="card"
          style="margin-top:24px"
        >

          <h3>
            Required documents
          </h3>

          <p>
            10th & 12th marksheets, graduation records
            for PG, entrance scorecard, government photo ID,
            category certificate where applicable,
            transfer and migration certificates.
          </p>

        </div>

      </div>

    </section>

  `);

}


