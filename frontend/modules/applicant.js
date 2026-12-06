async function applicant() {

  if (!token()) {

    location.hash =
      '#/login';

    return;

  }


  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          APPLICANT PORTAL
        </div>


        <h1 class="title">
          Your application.
        </h1>


        <div
          id="applicantContent"
        >

          <div class="card">
            Loading application…
          </div>

        </div>

      </div>

    </section>

  `);


  const container =
    document.getElementById(
      'applicantContent'
    );


  if (!container) {
    return;
  }


  try {

    const data =
      await api(
        '/applications/me'
      );


    const applications =
      Array.isArray(data)
        ? data
        : (
            Array.isArray(data?.items)
              ? data.items
              : (
                  Array.isArray(data?.applications)
                    ? data.applications
                    : []
                )
          );


    if (!applications.length) {

      container.innerHTML = `

        <div class="card">

          <h2>
            No application yet
          </h2>


          <p class="muted">
            Start your Arya University 2027
            application journey.
          </p>


          <button
            class="btn primary"
            id="startApplication"
            type="button"
          >
            Start an application
          </button>


          <a
            class="btn light"
            href="#/programmes"
          >
            Explore Programmes
          </a>

        </div>

      `;


      const startButton =
        document.getElementById(
          'startApplication'
        );


      if (startButton) {

        startButton.onclick =
          createApp;

      }


      return;

    }


    container.innerHTML = `

      <div class="grid">

        ${
          applications
            .map(applicationCard)
            .join('')
        }

      </div>

    `;


    /*
     * Bind application actions.
     */

    applications.forEach(
      application => {

        const viewButton =
          document.querySelector(
            `[data-view-application="${application?.id}"]`
          );


        if (viewButton) {

          viewButton.onclick =
            () =>
              viewApplication(
                application?.id
              );

        }


        const paymentButton =
          document.querySelector(
            `[data-pay-application="${application?.id}"]`
          );


        if (paymentButton) {

          paymentButton.onclick =
            () =>
              demoPay(
                application?.id
              );

        }

      }
    );


  } catch (error) {

    /*
     * Some backend versions return 404/401 when
     * there is no application. Treat only an
     * authenticated empty response as empty.
     */

    container.innerHTML = `

      <div class="card error">

        <h3>
          Unable to load your application.
        </h3>

        <p>
          ${esc(
            error?.message ||
            'Please try again.'
          )}
        </p>

        <button
          class="btn primary"
          type="button"
          onclick="location.reload()"
        >
          Retry
        </button>

      </div>

    `;

  }

}


/* =========================================================
   APPLICATION CARD
========================================================= */

function applicationCard(application) {

  const id =
    application?.id;


  const status =
    application?.status ||
    'draft';


  const programme =
    application?.programme_name ||
    application?.programme?.name ||
    application?.programme ||
    'Programme not specified';


  const paymentStatus =
    application?.payment_status ||
    application?.payment?.status ||
    'pending';


  const created =
    application?.created_at;


  return `

    <article class="card application-card">

      <div
        class="application-top"
      >

        <span class="tag">
          Application #${esc(id)}
        </span>


        <span class="status">
          ${esc(status)}
        </span>

      </div>


      <h2>
        ${esc(programme)}
      </h2>


      ${
        created
          ? `

            <p class="muted">
              Created:
              ${esc(created)}
            </p>

          `
          : ''
      }


      <div class="application-meta">

        <div>

          <strong>
            Status
          </strong>

          <span>
            ${esc(status)}
          </span>

        </div>


        <div>

          <strong>
            Payment
          </strong>

          <span>
            ${esc(paymentStatus)}
          </span>

        </div>

      </div>


      <div class="actions">


        <button
          class="btn dark"
          type="button"
          data-view-application="${esc(id)}"
        >
          View Application
        </button>


        ${
          String(
            paymentStatus
          ).toLowerCase() !== 'paid'

            ? `

              <button
                class="btn primary"
                type="button"
                data-pay-application="${esc(id)}"
              >
                Pay Application Fee
              </button>

            `

            : `

              <span class="notice success">
                Payment completed
              </span>

            `
        }


      </div>

    </article>

  `;

}

/* =========================================================
   CREATE APPLICATION
========================================================= */

async function createApp() {

  if (!token()) {

    location.hash =
      '#/login';

    return;

  }


  try {

    /*
     * Fetch programme catalogue.
     */

    const data =
      await api(
        '/programmes'
      );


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


    if (!list.length) {

      throw new Error(
        'No programmes are currently available.'
      );

    }


    /*
     * Use the first configured programme
     * as the initial application target.
     */

    const programme =
      list[0];


    const programmeId =
      Number(
        programme?.id ??
        programme?.programme_id
      );


    if (!Number.isFinite(programmeId) || programmeId <= 0) {

      throw new Error(
        'No valid programme ID was returned.'
      );

    }


    /*
     * Create application.
     */

    const response =
      await api(
        '/applications',
        {
          method: 'POST',

          body:
            JSON.stringify({

              programme_id: programmeId,
              status: 'Draft'

            })
        }
      );


    /*
     * Keep the response available for debugging.
     */

    window.__lastApplication =
      response;


    /*
     * Reload the applicant portal directly.
     *
     * This avoids relying on a hashchange race
     * between application creation and
     * GET /applications/me.
     */

    await applicant();


  } catch (error) {

    alert(
      error?.message ||
      'Unable to start application.'
    );

  }

}

/* =========================================================
   VIEW APPLICATION
========================================================= */

async function viewApplication(id) {

  if (!token()) {

    location.hash =
      '#/login';

    return;

  }


  layout(`

    <section class="section">

      <div class="wrap">

        <div
          id="applicationDetail"
        >

          <div class="card">
            Loading application…
          </div>

        </div>

      </div>

    </section>

  `);


  const container =
    document.getElementById(
      'applicationDetail'
    );


  if (!container) {
    return;
  }


  try {

    const data =
      await api(
        '/applications/' +
        encodeURIComponent(id)
      );


    const programme =
      data?.programme_name ||
      data?.programme?.name ||
      data?.programme ||
      'Programme';


    container.innerHTML = `

      <div class="card">

        <div class="eyebrow">
          APPLICATION
        </div>


        <h1 class="title">
          Application #${esc(
            data?.id ??
            id
          )}
        </h1>


        <div class="application-meta">


          <div>

            <strong>
              Programme
            </strong>

            <span>
              ${esc(programme)}
            </span>

          </div>


          <div>

            <strong>
              Status
            </strong>

            <span>
              ${esc(
                data?.status ||
                'draft'
              )}
            </span>

          </div>


          <div>

            <strong>
              Payment
            </strong>

            <span>
              ${esc(
                data?.payment_status ||
                data?.payment?.status ||
                'pending'
              )}
            </span>

          </div>


        </div>


        <h3>
          Applicant information
        </h3>


        <div class="grid cards">


          <div class="card">

            <strong>
              Name
            </strong>

            <p>
              ${esc(
                data?.applicant_name ||
                data?.user_name ||
                data?.applicant?.name ||
                '—'
              )}
            </p>

          </div>


          <div class="card">

            <strong>
              Email
            </strong>

            <p>
              ${esc(
                data?.email ||
                data?.applicant?.email ||
                '—'
              )}
            </p>

          </div>


          <div class="card">

            <strong>
              Application ID
            </strong>

            <p>
              ${esc(
                data?.id ??
                id
              )}
            </p>

          </div>


        </div>


        <div class="actions">

          <a
            class="btn light"
            href="#/applicant"
          >
            ← Back to Portal
          </a>


          ${
            String(
              data?.payment_status ||
              data?.payment?.status ||
              ''
            ).toLowerCase() !== 'paid'

              ? `

                <button
                  class="btn primary"
                  type="button"
                  id="detailPayButton"
                >
                  Pay Application Fee
                </button>

              `

              : `

                <span class="notice success">Payment completed</span>
                <a class="btn light" href="#/receipt/${encodeURIComponent(id)}">View receipt</a>

              `
          }
          <a class="btn light" href="#/documents/${encodeURIComponent(id)}">Manage documents</a>
          <button class="btn light" type="button" id="timelineButton">Refresh activity timeline</button>
        </div>
        <div id="applicationTimeline" class="mt"></div>

      </div>

    `;


    const payButton =
      document.getElementById(
        'detailPayButton'
      );


    if (payButton) payButton.onclick = () => demoPay(id);
    const timelineButton=document.getElementById('timelineButton');
    if(timelineButton) timelineButton.onclick=async()=>{try{const events=await api(`/applications/${encodeURIComponent(id)}/timeline`);document.getElementById('applicationTimeline').innerHTML=`<div class="card"><h3>Application activity</h3>${events.map(e=>`<p><strong>${esc(e.event_type.replaceAll('_',' '))}</strong> · ${esc(e.created_at||'')} <span class="muted">${esc(JSON.stringify(e.details||{}))}</span></p>`).join('')||'<p>No activity recorded yet.</p>'}</div>`;}catch(e){document.getElementById('applicationTimeline').innerHTML=`<div class="notice error">${esc(e.message||'Unable to load timeline')}</div>`;}};

  } catch (error) {

    container.innerHTML = `

      <div class="card error">

        <h3>
          Unable to load application.
        </h3>


        <p>
          ${esc(
            error?.message ||
            'Application could not be loaded.'
          )}
        </p>


        <a
          class="btn light"
          href="#/applicant"
        >
          Back to Portal
        </a>

      </div>

    `;

  }

}

/* =========================================================
   DEMO PAYMENT
========================================================= */

async function demoPay(id) {

  if (!token()) {

    location.hash =
      '#/login';

    return;

  }

  try {

    /*
     * Demo-only payment flow.
     *
     * Never collect real card/bank information
     * in this frontend.
     */

    const response =
      await api(
        '/applications/' +
        encodeURIComponent(id) +
        '/payment',
        {
          method: 'POST',

          body:
            JSON.stringify({

              demo:
                true,

              amount:
                1200

            })
        }
      );


    alert(
      response?.message ||
      'Demo payment completed successfully.'
    );


    /*
     * We are already on #/applicant.
     * Setting the same hash again does not trigger
     * the router/hashchange event.
     *
     * Reload the applicant portal directly so the
     * newly-persisted PAID state is rendered.
     */

    await applicant();


  } catch (error) {

    alert(
      error?.message ||
      'Demo payment could not be completed.'
    );

  }

}

/* =========================================================
   DOCUMENTS
========================================================= */

async function documents(id) {

  if (!token()) {

    location.hash =
      '#/login';

    return;

  }


  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          DOCUMENTS
        </div>


        <h1 class="title">
          Application documents.
        </h1>


        <form id="documentUploadForm" class="card form">
          <h2>Upload an application document</h2>
          <p class="muted">Accepted file extensions: PDF, PNG, JPG/JPEG, DOC/DOCX and TXT. Maximum size is configured by the server.</p>
          <input type="file" id="applicationFile" required accept=".pdf,.png,.jpg,.jpeg,.doc,.docx,.txt">
          <button class="btn primary" type="submit">Upload document</button>
          <div id="documentUploadMessage"></div>
        </form>
        <div id="verificationSummary" class="card mt"></div>
        <div
          id="documents"
          class="grid"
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
      'documents'
    );


  if (!container) {
    return;
  }


  try {

    const data =
      await api(
        '/applications/' +
        encodeURIComponent(id) +
        '/documents'
      );


    const list =
      Array.isArray(data)
        ? data
        : (
            Array.isArray(data?.items)
              ? data.items
              : (
                  Array.isArray(data?.documents)
                    ? data.documents
                    : []
                )
          );


    container.innerHTML =
      list.length

        ? list
            .map(
              document => `

                <article class="card">

                  <h3>
                    ${esc(
                      document?.name ||
                      document?.filename ||
                      document?.document_type ||
                      'Document'
                    )}
                  </h3>


                  <p>
                    Status:
                    ${esc(
                      document?.status ||
                      'pending'
                    )}
                  </p>


                  ${
                    document?.verification_status
                      ? `

                        <p>
                          Verification:
                          ${esc(
                            document.verification_status
                          )}
                        </p>

                      `
                      : ''
                  }

                </article>

              `
            )
            .join('')

        : `

            <div class="card">

              No documents uploaded yet.

            </div>

          `;
    const summary=await api(`/applications/${encodeURIComponent(id)}/verification-summary`);
    document.getElementById('verificationSummary').innerHTML=`<h3>Verification summary</h3><p>Total documents: ${esc(summary.document_count)} · Pending: ${esc(summary.pending)}</p><p class="muted">${esc(summary.review_note)}</p>`;
    document.getElementById('documentUploadForm').onsubmit=async ev=>{ev.preventDefault();const file=document.getElementById('applicationFile').files[0];const msg=document.getElementById('documentUploadMessage');if(!file)return;const fd=new FormData();fd.append('file',file);try{await api(`/applications/${encodeURIComponent(id)}/documents`,{method:'POST',body:fd});msg.innerHTML='<div class="notice success">Document uploaded and queued for staff review.</div>';await documents(id);}catch(e){msg.innerHTML=`<div class="notice error">${esc(e.message||'Upload failed')}</div>`;}};

  } catch (error) {

    container.innerHTML = `

      <div class="card error">

        ${esc(
          error?.message ||
          'Unable to load documents.'
        )}

      </div>

    `;

  }

}


/* =========================================================
   DEMO RECEIPT VIEW
========================================================= */
async function receiptPage(id){
  if(!token()){location.hash='#/login';return;}
  layout(`<section class="section"><div class="wrap"><div id="receiptContent" class="card">Loading receipt…</div></div></section>`);
  try{const r=await api(`/applications/${encodeURIComponent(id)}/receipt`);document.getElementById('receiptContent').innerHTML=`<div class="eyebrow">ARYA UNIVERSITY · DEMO RECEIPT</div><h1 class="title">Payment receipt</h1><p><strong>Receipt:</strong> ${esc(r.receipt_id)}</p><p><strong>Application:</strong> ${esc(r.application_no)}</p><p><strong>Applicant:</strong> ${esc(r.applicant_name)}</p><p><strong>Programme:</strong> ${esc(r.programme)}</p><p><strong>Amount:</strong> ${esc(r.currency)} ${formatINR(r.amount)}</p><p><strong>Status:</strong> ${esc(r.payment_status)}</p><p><strong>Recorded:</strong> ${esc(r.paid_at||'')}</p><div class="notice">${esc(r.demo_notice)}</div><button class="btn light" onclick="window.print()">Print receipt</button></div>`;}catch(e){document.getElementById('receiptContent').innerHTML=`<div class="notice error">${esc(e.message||'Receipt unavailable')}</div>`;}
}

