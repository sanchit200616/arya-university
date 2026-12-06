/* =========================================================
   LOGIN / REGISTER
========================================================= */

function login() {

  layout(`

    <section class="section">

      <div class="wrap">

        <div class="card form">

          <div class="eyebrow">
            APPLICANT PORTAL
          </div>


          <h1
            class="title"
            id="authTitle"
          >
            Sign in
          </h1>


          <form id="authForm">


            <div
              id="nameField"
              class="hidden"
            >

              <label for="name">
                Full name
              </label>

              <input
                id="name"
                name="name"
                autocomplete="name"
              >

            </div>


            <label for="email">
              Email
            </label>

            <input
              id="email"
              name="email"
              type="email"
              autocomplete="email"
              required
            >


            <label for="password">
              Password
            </label>

            <input
              id="password"
              name="password"
              type="password"
              minlength="8"
              autocomplete="current-password"
              required
            >


            <label for="otp">Authenticator code (if enabled)</label><input id="otp" inputmode="numeric" autocomplete="one-time-code" maxlength="6"><div id="authMsg"></div>


            <button
              class="btn primary"
              type="submit"
            >
              Continue
            </button>


          </form>


          <p>

            <button
              class="btn light"
              id="switchAuth"
              type="button"
            >
              Create account
            </button>

          </p>


        </div>

      </div>

    </section>

  `);


  let registerMode =
    false;


  const switchButton =
    document.getElementById(
      'switchAuth'
    );


  const title =
    document.getElementById(
      'authTitle'
    );


  const nameField =
    document.getElementById(
      'nameField'
    );


  const nameInput =
    document.getElementById(
      'name'
    );


  const emailInput =
    document.getElementById(
      'email'
    );


  const passwordInput =
    document.getElementById(
      'password'
    );


  const form =
    document.getElementById(
      'authForm'
    );


  const message =
    document.getElementById(
      'authMsg'
    );


  if (
    !switchButton ||
    !title ||
    !nameField ||
    !nameInput ||
    !emailInput ||
    !passwordInput ||
    !form ||
    !message
  ) {
    return;
  }


  switchButton.onclick = () => {

    registerMode =
      !registerMode;


    title.textContent =
      registerMode
        ? 'Create account'
        : 'Sign in';


    nameField.classList.toggle(
      'hidden',
      !registerMode
    );


    switchButton.textContent =
      registerMode
        ? 'Back to sign in'
        : 'Create account';


    nameInput.required =
      registerMode;


    passwordInput.autocomplete =
      registerMode
        ? 'new-password'
        : 'current-password';

  };


  form.onsubmit =
    async event => {

      event.preventDefault();


      message.innerHTML = '';


      const email =
        emailInput.value.trim();


      const password =
        passwordInput.value;


      try {

        const payload = {
          email,
          password, otp: document.getElementById("otp").value || null
        };


        if (registerMode) {

          payload.full_name =
            nameInput.value.trim();

        }


        const response =
          await api(
            registerMode
              ? '/auth/register'
              : '/auth/login',
            {
              method: 'POST',
              body:
                JSON.stringify(payload)
            }
          );


        if (!response?.access_token) {

          throw new Error(
            'Authentication succeeded but no access token was returned.'
          );

        }


        localStorage.setItem(
          'arya_university_token',
          response.access_token
        );


        location.hash =
          '#/applicant';


      } catch (error) {

        message.innerHTML = `

          <div class="notice error">

            ${esc(
              error?.message ||
              'Authentication failed.'
            )}

          </div>

        `;

      }

    };

}
