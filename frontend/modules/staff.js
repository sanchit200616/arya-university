/* =========================================================
   OFFICER DASHBOARD
========================================================= */

async function officer() {

  if (!token()) {

    location.hash =
      '#/login';

    return;

  }


  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          OFFICER PORTAL
        </div>


        <h1 class="title">
          Admissions dashboard.
        </h1>


        <div
          id="officerDashboard"
          class="grid cards"
        >

          <div class="card">
            Loading dashboard…
          </div>

        </div>


        <div
          id="officerApplications"
          style="margin-top:24px"
        ></div>

      </div>

    </section>

  `);


  const dashboard =
    document.getElementById(
      'officerDashboard'
    );


  const applications =
    document.getElementById(
      'officerApplications'
    );


  if (
    !dashboard ||
    !applications
  ) {
    return;
  }


  try {

    const summary =
      await api(
        '/officer/dashboard'
      );


    dashboard.innerHTML = `

      <article class="card">

        <span class="tag">
          Total
        </span>

        <h2>
          ${esc(
            summary?.total_applications ??
            summary?.total ??
            0
          )}
        </h2>

        <p>
          Applications
        </p>

      </article>


      <article class="card">

        <span class="tag">
          Pending
        </span>

        <h2>
          ${esc(
            summary?.pending ??
            summary?.pending_applications ??
            0
          )}
        </h2>

        <p>
          Pending review
        </p>

      </article>


      <article class="card">

        <span class="tag">
          Verified
        </span>

        <h2>
          ${esc(
            summary?.verified ??
            summary?.verified_applications ??
            0
          )}
        </h2>

        <p>
          Admitted
        </p>

      </article>

    `;


    const data =
      await api(
        '/officer/applications'
      );


    const list =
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


    applications.innerHTML = `

      <div class="card">

        <h2>
          Applications
        </h2>


        <div class="table-wrap">

          <table>

            <thead>

              <tr>

                <th>
                  ID
                </th>

                <th>
                  Applicant
                </th>

                <th>
                  Programme
                </th>

                <th>
                  Status
                </th>

                <th>
                  Update
                </th>

              </tr>

            </thead>


            <tbody>

              ${
                list
                  .map(
                    item => `

                      <tr>

                        <td>
                          ${esc(
                            item?.id ??
                            '—'
                          )}
                        </td>

                        <td>
                          ${esc(
                            item?.applicant_name ||
                            item?.user_name ||
                            item?.email ||
                            '—'
                          )}
                        </td>

                        <td>
                          ${esc(
                            item?.programme_name ||
                            item?.programme?.name ||
                            '—'
                          )}
                        </td>

                        <td>
                          ${esc(
                            item?.status ||
                            '—'
                          )}
                        </td>

                        <td>
                          <select aria-label="Application status" data-status-select="${esc(item?.id)}">
                            ${['Draft','Submitted','Under Review','Shortlisted','Offered','Rejected','Admitted'].map(value => `<option value="${value}" ${value === item?.status ? 'selected' : ''}>${value}</option>`).join('')}
                          </select>
                          <button class="btn light" type="button" data-status-save="${esc(item?.id)}">Save</button>
                        </td>

                      </tr>

                    `
                  )
                  .join('') ||

                `

                  <tr>

                    <td colspan="4">
                      No applications found.
                    </td>

                  </tr>

                `
              }

            </tbody>

          </table>

        </div>

      </div>

    `;

    list.forEach(item => {
      const saveButton = applications.querySelector(`[data-status-save="${item?.id}"]`);
      const statusSelect = applications.querySelector(`[data-status-select="${item?.id}"]`);
      if (saveButton && statusSelect) {
        saveButton.addEventListener('click', async () => {
          saveButton.disabled = true;
          try {
            await api(`/applications/${encodeURIComponent(item.id)}/status?status=${encodeURIComponent(statusSelect.value)}`, { method: 'PATCH' });
            saveButton.textContent = 'Saved';
          } catch (error) {
            alert(error?.message || 'Status update failed.');
          } finally {
            saveButton.disabled = false;
          }
        });
        
      }
    });

        const docs = await api('/officer/documents');
    const documentList = Array.isArray(docs) ? docs : [];

    const scanLabels = {
      CLEAN: 'Scan passed',
      NOT_SCANNED: 'Awaiting malware scan',
      ERROR: 'Malware scan failed',
      INFECTED: 'Unsafe document',
      UNKNOWN: 'Scan status unavailable'
    };

    applications.insertAdjacentHTML(
      'beforeend',
      `
      <div class="card mt">
        <h2>Document review queue</h2>

        <p class="muted">
          Documents require a successful malware scan
          before verification. A successful scan does
          not establish document authenticity.
        </p>

        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Applicant</th>
                <th>Application</th>
                <th>Document</th>
                <th>Malware scan</th>
                <th>Review</th>
              </tr>
            </thead>

            <tbody>
              ${
                documentList.map(d => {
                  const scanStatus =
                    d.scan_status || 'UNKNOWN';

                  const canVerify =
                    scanStatus === 'CLEAN';

                  const scanLabel =
                    Object.prototype.hasOwnProperty.call(
                      scanLabels,
                      scanStatus
                    )
                      ? scanLabels[scanStatus]
                      : scanLabels.UNKNOWN;

                  return `
                    <tr>
                      <td>${esc(d.applicant_name)}</td>
                      <td>${esc(d.application_no)}</td>
                      <td>${esc(d.filename)}</td>

                      <td>
                        <span class="tag">
                          ${esc(scanLabel)}
                        </span>
                      </td>

                      <td>
                        <select
                          data-doc-status="${esc(d.id)}"
                          aria-label="Document review status"
                        >
                          <option
                            value="PENDING"
                            ${d.verification_status === 'PENDING'
                              ? 'selected' : ''}
                          >
                            PENDING
                          </option>

                          <option
                            value="VERIFIED"
                            ${d.verification_status === 'VERIFIED'
                              ? 'selected' : ''}
                            ${canVerify ? '' : 'disabled'}
                          >
                            VERIFIED
                          </option>

                          <option
                            value="REJECTED"
                            ${d.verification_status === 'REJECTED'
                              ? 'selected' : ''}
                          >
                            REJECTED
                          </option>
                        </select>

                        <button
                          class="btn light"
                          data-doc-save="${esc(d.id)}"
                          type="button"
                        >
                          Save
                        </button>

                        ${
                          !canVerify
                            ? `<p class="muted">
                                Verification requires a
                                successful malware scan.
                              </p>`
                            : ''
                        }
                      </td>
                    </tr>
                  `;
                }).join('') ||
                `<tr>
                  <td colspan="5">
                    No uploaded documents.
                  </td>
                </tr>`
              }
            </tbody>
          </table>
        </div>
      </div>
      `
    );

    documentList.forEach(d => {
      const documentId = Number(d.id);

      if (
        !Number.isSafeInteger(documentId) ||
        documentId <= 0
      ) {
        return;
      }

      const button = applications.querySelector(
        `[data-doc-save="${documentId}"]`
      );

      const select = applications.querySelector(
        `[data-doc-status="${documentId}"]`
      );

      if (!button || !select) return;

      select.addEventListener('change', () => {
        button.textContent = 'Save';
      });

      button.addEventListener('click', async () => {
        const selectedStatus = select.value;

        if (
          !['PENDING', 'VERIFIED', 'REJECTED']
            .includes(selectedStatus)
        ) {
          alert('Invalid document review status.');
          return;
        }

        if (
          selectedStatus === 'VERIFIED' &&
          d.scan_status !== 'CLEAN'
        ) {
          alert(
            'Verification requires a successful malware scan.'
          );
          return;
        }

        button.disabled = true;
        select.disabled = true;
        button.textContent = 'Saving...';

        try {
          await api(
            `/officer/documents/${documentId}/review?status=${
              encodeURIComponent(selectedStatus)
            }`,
            { method: 'PATCH' }
          );

          d.verification_status = selectedStatus;
          button.textContent = 'Saved';

        } catch (error) {
          button.textContent = 'Save';

          alert(
            error?.message ||
            'Document review failed.'
          );

        } finally {
          button.disabled = false;
          select.disabled = false;
        }
      });
    });
    

  } catch (error) {

    dashboard.innerHTML = `

      <div class="card error">

        ${esc(
          error?.message ||
          'Unable to load officer dashboard.'
        )}

      </div>

    `;

  }

}


/* =========================================================
   ADMIN CONSOLE
========================================================= */
async function adminConsole(){
  if(!token()){location.hash='#/login';return;}
  layout(`<section class="section"><div class="wrap"><div class="eyebrow">ADMINISTRATION</div><h1 class="title">University operations console</h1><div id="adminStats" class="grid cards"><div class="card">Loading administration data…</div></div><div class="card mt"><h2>Create staff account</h2><p class="muted">Only an administrator can provision admissions officers or another administrator.</p><form id="staffCreateForm"><label>Full name<input id="staffName" required></label><label>Email<input id="staffEmail" type="email" required></label><label>Temporary password (minimum 12 characters)<input id="staffPassword" type="password" minlength="12" required></label><label>Role<select id="staffRole"><option value="officer">Admissions officer</option><option value="admin">Administrator</option></select></label><button class="btn primary">Create account</button><div id="staffMessage"></div></form></div><div class="card mt"><h2>Knowledge base management</h2><p class="muted">Publish and maintain source articles used by the public knowledge search and optional Arya Admission AI retrieval context.</p><form id="knowledgeArticleForm"><label>Article slug<input id="knowledgeSlug" required placeholder="admissions-faq"></label><label>Title<input id="knowledgeTitle" required></label><label>Category<input id="knowledgeCategory" value="admissions" required></label><label>Content<textarea id="knowledgeContent" rows="5" required></textarea></label><button class="btn primary">Publish knowledge article</button><div id="knowledgeArticleMessage"></div></form></div><div class="card mt"><h2>Eligibility policy versions</h2><p class="muted">Publish a new illustrative policy snapshot. This does not represent approved university admission policy.</p><label>Category relief (percentage points, JSON)<textarea id="policyRelief">{"SC":5,"ST":5,"OBC-NCL":5}</textarea></label><label>Scholarship tiers (JSON)<textarea id="policyTiers">[{"minimum_percentage":95,"percent":50},{"minimum_percentage":90,"percent":25}]</textarea></label><button class="btn primary" id="publishPolicy">Publish policy version</button><div id="policyMessage"></div></div></div></section>`);
  const stats=document.getElementById('adminStats');
  try{const d=await api('/admin/dashboard');stats.innerHTML=Object.entries(d).map(([k,v])=>`<article class="card"><span class="tag">${esc(k.replaceAll('_',' '))}</span><h2>${esc(v)}</h2></article>`).join('');}catch(e){stats.innerHTML=`<div class="card error">${esc(e.message||'Admin access required')}</div>`;}
  document.getElementById('staffCreateForm').onsubmit=async ev=>{ev.preventDefault();const msg=document.getElementById('staffMessage');try{const r=await api('/admin/users',{method:'POST',body:JSON.stringify({full_name:document.getElementById('staffName').value,email:document.getElementById('staffEmail').value,password:document.getElementById('staffPassword').value,role:document.getElementById('staffRole').value})});msg.innerHTML=`<div class="notice success">Created ${esc(r.role)} account: ${esc(r.email)}</div>`;}catch(e){msg.innerHTML=`<div class="notice error">${esc(e.message||'Account creation failed')}</div>`;}};
  document.getElementById('knowledgeArticleForm').onsubmit=async ev=>{ev.preventDefault();const msg=document.getElementById('knowledgeArticleMessage');try{const r=await api('/admin/knowledge/articles',{method:'POST',body:JSON.stringify({slug:document.getElementById('knowledgeSlug').value,title:document.getElementById('knowledgeTitle').value,category:document.getElementById('knowledgeCategory').value,content:document.getElementById('knowledgeContent').value,published:true})});msg.innerHTML=`<div class="notice success">Published: ${esc(r.title)}</div>`;ev.target.reset();}catch(e){msg.innerHTML=`<div class="notice error">${esc(e.message||'Unable to publish article')}</div>`;}};
  document.getElementById('publishPolicy').onclick=async()=>{const msg=document.getElementById('policyMessage');try{const policy={category_relief:JSON.parse(document.getElementById('policyRelief').value),scholarships:JSON.parse(document.getElementById('policyTiers').value)};const r=await api('/admin/eligibility/policy',{method:'POST',body:JSON.stringify(policy)});msg.innerHTML=`<div class="notice success">Published policy version ${esc(r.version)}.</div>`;}catch(e){msg.innerHTML=`<div class="notice error">${esc(e.message||'Policy update failed. Check JSON format.')}</div>`;}};
}

/* =========================================================
   ANALYTICS
========================================================= */

async function analytics() {

  if (!token()) {

    location.hash =
      '#/login';

    return;

  }


  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          ANALYTICS
        </div>


        <h1 class="title">
          Admissions intelligence.
        </h1>


        <div
          id="analytics"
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
      'analytics'
    );


  if (!container) {
    return;
  }


  try {

    const data =
      await api(
        '/analytics/summary'
      );


    const entries =
      Object.entries(
        data || {}
      );


    container.innerHTML =
      entries.length

        ? entries
            .map(
              ([key, value]) => `

                <article class="card">

                  <span class="tag">
                    ${esc(key)}
                  </span>

                  <h2>
                    ${
                      typeof value === 'object'
                        ? esc(
                            JSON.stringify(
                              value
                            )
                          )
                        : esc(value)
                    }
                  </h2>

                </article>

              `
            )
            .join('')

        : `

            <div class="card">
              No analytics data available.
            </div>

          `;


  } catch (error) {

    container.innerHTML = `

      <div class="card error">

        ${esc(
          error?.message ||
          'Unable to load analytics.'
        )}

      </div>

    `;

  }

}


/* =========================================================
   NOTIFICATIONS
========================================================= */

async function notifications() {

  if (!token()) {

    location.hash =
      '#/login';

    return;

  }


  layout(`

    <section class="section">

      <div class="wrap">

        <div class="eyebrow">
          NOTIFICATIONS
        </div>


        <h1 class="title">
          Your notifications.
        </h1>


        <div
          id="notifications"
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
      'notifications'
    );


  if (!container) {
    return;
  }


  try {

    const data =
      await api(
        '/notifications'
      );


    const list =
      Array.isArray(data)
        ? data
        : (
            Array.isArray(data?.items)
              ? data.items
              : (
                  Array.isArray(data?.notifications)
                    ? data.notifications
                    : []
                )
          );


    container.innerHTML =
      list.length

        ? list
            .map(
              item => `

                <article class="card">

                  <h3>
                    ${esc(
                      item?.title ||
                      'Notification'
                    )}
                  </h3>

                  <p>${esc(item?.message || item?.content || '')}</p>
                  ${item?.read ? '<span class="tag">READ</span>' : `<button class="btn light" data-notification-read="${esc(item.id)}">Mark as read</button>`}

                  ${
                    item?.created_at
                      ? `

                        <small>
                          ${esc(
                            item.created_at
                          )}
                        </small>

                      `
                      : ''
                  }

                </article>

              `
            )
            .join('')

        : `

            <div class="card">

              No notifications.

            </div>

          `;


    container.querySelectorAll('[data-notification-read]').forEach(button=>button.addEventListener('click',async()=>{try{await api(`/notifications/${encodeURIComponent(button.dataset.notificationRead)}/read`,{method:'PATCH'});button.textContent='Read';button.disabled=true;}catch(e){alert(e.message||'Unable to update notification');}}));

  } catch (error) {

    container.innerHTML = `

      <div class="card error">

        ${esc(
          error?.message ||
          'Unable to load notifications.'
        )}

      </div>

    `;

  }

}

/* =========================================================
   APPLICANT PORTAL
========================================================= */

