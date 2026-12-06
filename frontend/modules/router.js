async function router() {

  const raw =
    location.hash
      .replace(/^#/, '')
      .replace(/^\/+/, '');


  const parts =
    raw
      ? raw.split('/')
      : [];


  const route =
    parts[0] || '';


  const id =
    parts[1];


  /*
   * Close mobile navigation before
   * every route transition.
   */

  const mobile =
    document.getElementById(
      'mobile'
    );


  if (mobile) {

    mobile.classList.remove(
      'open'
    );

  }


  switch (route) {


    /* -----------------------------------------------------
       HOME
    ----------------------------------------------------- */

    case '':
      home();
      break;


    case 'home':
      home();
      break;


    /* -----------------------------------------------------
       UNIVERSITY
    ----------------------------------------------------- */

    case 'about':
      about();
      break;

    case 'vision':
      visionPage();
      break;

    case 'smart-campus':
      campusPage();
      break;

    case 'technology':
    case 'labs':
      technologyPage();
      break;

    case 'student-life':
    case 'clubs':
      studentLifePage();
      break;


    case 'academics':
      academics();
      break;


    case 'faculty':
      faculty();
      break;


    case 'research':
      research();
      break;


    case 'campus':
    case 'campus-life':
      campus();
      break;


    case 'placements':
    case 'careers':
      placements();
      break;


    case 'international':
      international();
      break;


    case 'contact':
      contact();
      break;


    /* -----------------------------------------------------
       ACADEMIC DISCOVERY
    ----------------------------------------------------- */

    case 'global-courses':
      await globalCoursesPage();
      break;

    case 'programmes':

      if (id) {

        await programme(id);

      } else {

        await programmes();

      }

      break;


    /*
     * Compatibility route.
     *
     * Older programme cards may use
     * #/programme/:id.
     */

    case 'programme':

      if (id) {

        await programme(id);

      } else {

        await programmes();

      }

      break;


    case 'compare':
    case 'comparison':
      await compare();
      break;


    case 'eligibility':
      eligibility();
      break;


    case 'fees':
      await fees();
      break;


    case 'scholarships':
      scholarships();
      break;


    /* -----------------------------------------------------
       ADMISSIONS
    ----------------------------------------------------- */

    case 'admissions':
      admissions();
      break;


    case 'enquiry':
      enquiry();
      break;


    /* -----------------------------------------------------
       AI
    ----------------------------------------------------- */

    case 'assistant':
    case 'ai':
      assistant();
      break;


    case 'knowledge':
      await knowledge();
      break;


    /* -----------------------------------------------------
       AUTH
    ----------------------------------------------------- */

    case 'v7':
      renderV7Hub();
      break;
    case 'v9':
      renderV9Governance();
      break;
    case 'v91':
      renderV91Command();
      break;

    case 'security':
      securityPage();
      break;
    case 'login':

      if (token()) {

        location.hash =
          '#/applicant';

      } else {

        login();

      }

      break;


    case 'logout':
      logout();
      break;


    /* -----------------------------------------------------
       APPLICANT
    ----------------------------------------------------- */

    case 'apply':
      applyPage();
      break;

    case 'applicant':
    case 'portal':
      await applicant();
      break;


    case 'application':

      if (id) {

        await viewApplication(id);

      } else {

        await applicant();

      }

      break;


    case 'receipt':
      if (id) await receiptPage(id); else await applicant();
      break;

    case 'documents':

      if (id) {

        await documents(id);

      } else {

        await applicant();

      }

      break;


    /* -----------------------------------------------------
       OFFICER
    ----------------------------------------------------- */

    case 'officer':
      await officer();
      break;

    case 'admin':
      await adminConsole();
      break;


    case 'analytics':
      await analytics();
      break;


    case 'notifications':
      await notifications();
      break;


    /* -----------------------------------------------------
       FALLBACK
    ----------------------------------------------------- */

    default:

      home();

      break;

  }

}


/* =========================================================
   ROUTER EVENTS
========================================================= */

window.addEventListener(
  'hashchange',
  router
);


window.addEventListener(
  'load',
  router
);


/* =========================================================
   GLOBAL COMPATIBILITY EXPORTS
========================================================= */

window.router =
  router;


window.api =
  api;
window.sendChat =
  sendChat;

window.token =
  token;


window.getToken =
  token;


window.toggleMenu =
  toggleMenu;


window.createApp =
  createApp;


/*
 * Backward-compatible alias.
 */

window.createApplication =
  createApp;


window.logout =
  logout;


window.assistant =
  assistant;


window.eligibility =
  eligibility;


window.programmes =
  programmes;


window.programme =
  programme;


window.applicant =
  applicant;


/* =========================================================
   DEVELOPMENT DEBUG INFO
========================================================= */

if (
  window.location.hostname ===
  'localhost' ||
  window.location.hostname ===
  '127.0.0.1'
) {

  window.__ARYA_UNIVERSITY_DEBUG__ = {

    api: API,

    authenticated:
      Boolean(token()),

    version:
      'Arya University Public Demonstration Edition',

    ai:
      'Arya Admission AI'

  };

}