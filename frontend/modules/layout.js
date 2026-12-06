/* =========================================================
   MOBILE NAVIGATION
========================================================= */

function toggleMenu() {

  const mobile =
    document.getElementById('mobile');

  if (!mobile) {
    return;
  }

  const open = mobile.classList.toggle('open');
  document.querySelector('.hamb')?.setAttribute('aria-expanded', String(open));
}


/* =========================================================
   GLOBAL LAYOUT
========================================================= */

function nav() {

  return `

    <header class="nav">

      <div class="wrap navin">

        <a
          href="#/"
          aria-label="Arya University home"
        >

          <img
            class="logo"
            src="/arya-logo.svg"
            alt="Arya University"
          >

        </a>


        <nav class="links">

          <a href="#/programmes">
            Programmes
          </a>
          <a href="#/global-courses">Global Courses</a>

          <a href="#/admissions">
            Admissions
          </a>

          <a href="#/about">University</a>
          <a href="#/vision">Vision</a>
          <a href="#/smart-campus">Campus</a>
          <a href="#/technology">Labs</a>
          <a href="#/student-life">Student Life</a>
          <a href="#/institutional">University Services</a>

          <a href="#/academics">
            Academics
          </a>

          <a href="#/eligibility">
            Eligibility
          </a>

          <a href="#/assistant">
            Arya Admission AI
          </a>


          ${
            token()

              ? `

                <a class="btn dark" href="#/applicant">Applicant Portal</a>
                ${['officer','admin'].includes(currentRole()) ? '<a class="btn light" href="#/officer">Officer Portal</a>' : ''}
                ${currentRole() === 'admin' ? '<a class="btn light" href="#/admin">Admin Console</a>' : ''}
                ${['admin','officer','faculty'].includes(currentRole()) ? '<a class="btn light" href="#/v9">Governance Centre</a>' : ''}
                ${['admin','officer'].includes(currentRole()) ? '<a class="btn light" href="#/v91">Finance & Intelligence</a>' : ''}
                ${currentRole() === 'student' ? '<a class="btn light" href="#/student">Student Portal</a>' : ''}
                <a class="btn light" href="#/logout">Sign out</a>

              `

              : `

                <a class="btn primary" href="#/login">Sign in</a>
                <a class="btn light" href="#/login">Sign up</a>
                <a class="btn dark" href="#/applicant">Applicant Portal</a>

              `
          }

        </nav>


        <button
          class="hamb"
          type="button"
          aria-label="Open navigation"
          aria-expanded="false" aria-controls="mobile"
          onclick="toggleMenu()"
        >
          ☰
        </button>

      </div>


      <div
        id="mobile"
        class="mobile-menu"
      >

        <!-- Navigation links are mirrored from desktop to preserve every role-specific destination. -->
      </div>

    </header>

  `;
}


/* =========================================================
   FOOTER
========================================================= */

function footer() {

  return `

    <footer class="footer">

      <div class="wrap footer-grid">

        <div>

          <img
            class="logo"
            src="/arya-logo.svg"
            alt="Arya University"
          >

          <p>
            A multidisciplinary, AI-native university platform
            for the 2027 admissions cycle.
          </p>

        </div>


        <div>

          <h4>
            Explore
          </h4>

          <p>
            <a href="#/programmes">
              Programmes
            </a>
          </p>

          <p>
            <a href="#/academics">
              Academics
            </a>
          </p>

          <p>
            <a href="#/about">
              University
            </a>
          </p>

          <p>
            <a href="#/admissions">
              Admissions
            </a>
          </p>

        </div>


        <div>

          <h4>
            AI
          </h4>

          <p>
            <a href="#/assistant">
              Arya Admission AI
            </a>
          </p>

          <p>
            <a href="#/eligibility">
              Eligibility Engine
            </a>
          </p>

        </div>


        <div>

          <h4>
            Policies
          </h4>

          <p>
            Privacy & Data Protection
          </p>

          <p>
            Accessibility
          </p>

          <p>
            Admissions Policy
          </p>

        </div>

      </div>

    </footer>

  `;
}


/* =========================================================
   LAYOUT
========================================================= */

function layout(body) {

  if (!app) {
    return;
  }

  app.innerHTML =
    '<a class="skip-link" href="#main-content">Skip to content</a>' + nav() +
    body +
    footer();
  const main = app.querySelector("main") || app.querySelector(".section, .detail");
  if(main){main.id="main-content";main.tabIndex=-1; app.querySelector(".skip-link").onclick=e=>{e.preventDefault();main.focus();main.scrollIntoView();};} else {app.querySelector(".skip-link").remove();}


  /*
   * Close mobile menu after rendering.
   */

  const mobile =
    document.getElementById('mobile');

  if (mobile) {
    mobile.innerHTML = document.querySelector('.links').innerHTML;
    mobile.classList.remove('open');
  }

}


