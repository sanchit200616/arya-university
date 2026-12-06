/* =========================================================
   LOGOUT
========================================================= */

function logout() {

  localStorage.removeItem(
    'arya_university_token'
  );


  localStorage.removeItem(
    'token'
  );


  localStorage.removeItem(
    'access_token'
  );


  location.hash =
    '#/';

}


/* =========================================================
   ROUTER
========================================================= */

function applyPage(){
 if(!token()){location.hash="#/login";return;}
 layout(`<section class="section"><div class="wrap"><div class="eyebrow">APPLICANT PORTAL</div><h1 class="title">Your application</h1><p class="muted">This is a fictional university demonstration. Use synthetic applicant information only. Do not enter real personal, academic or confidential information. Eligibility and scholarship assessments are preliminary. Country-specific qualification equivalence and visa checks are not performed by this demo.</p><form id="fullApplyForm" class="card form"><div id="applyMessage"></div><label>Programme<select name="programme_id" id="applyProgramme" required></select></label>
 <h3>Personal information</h3><div class="grid cards"><div><label>Full name<input name="full_name" required></label></div><div><label>Date of birth<input name="date_of_birth" type="date" required></label></div><div><label>Mobile number<input name="phone" type="tel" required></label></div><div><label>Email<input name="email" type="email" required></label></div><div><label>Gender<select name="gender"><option value="">Prefer not to say</option><option>Female</option><option>Male</option><option>Other</option></select></label></div><div><label>Applicant pathway<select name="application_pathway"><option value="domestic">Domestic applicant</option><option value="international">International applicant</option></select></label></div><div><label>Nationality<input name="nationality" value="Indian"></label></div><div><label>Country of current residence<input name="country_of_residence" value="India"></label></div></div>
 <h3>Address</h3><label>Address<textarea name="address" required></textarea></label><div class="grid cards"><div><label>City<input name="city" required></label></div><div><label>State<input name="state" required></label></div><div><label>PIN code<input name="pincode" required></label></div></div>
 <h3>Academic information</h3><div class="grid cards"><div><label>Highest qualification
<select name="qualification" required>
  <option value="">Select qualification</option>
  <option value="10+2">10+2 / Senior Secondary</option>
  <option value="equivalent">Recognized equivalent qualification (verification required)</option>
  <option value="diploma">Diploma</option>
  <option value="graduation">Graduation</option>
  <option value="post_graduation">Post Graduation</option>
</select>
</label></div><div><label>Board / University<input name="board"></label></div><div><label>Country where qualification was awarded<input name="country_of_education" value="India"></label></div><div><label>English proficiency (if applicable)<input name="english_proficiency" placeholder="IELTS / TOEFL / Medium of instruction / Not applicable"></label></div><div><label>Passing year<input name="passing_year" type="number" min="1990" max="2035"></label></div><div><label>Aggregate percentage<input name="academic_percentage" type="number" min="0" max="100" step="0.01" required></label></div><div><label>Applicant category<select name="category"><option value="GEN">General</option><option value="OBC-NCL">OBC-NCL</option><option value="SC">SC</option><option value="ST">ST</option></select></label></div><div>
<div>
  <label>
    Entrance examination / admission route
    <input
      name="entrance_exam"
      maxlength="255"
      placeholder="JEE Main / AUEE / Merit / Optional"
    >
  </label>
  <p class="muted">
    Select an applicable route for your programme.
    Examination evidence requires separate verification.
  </p>
</div>
<div>
  <label>
    Entrance score / rank (self-reported)
    <input name="entrance_score" maxlength="100">
  </label>
  <p class="muted">
    Scores are recorded but not independently verified
    by this demonstration.
  </p>
</div>
</div><label>Subjects studied<input name="subjects" placeholder="Physics, Chemistry, Mathematics"></label><label>Parent / guardian name<input name="guardian_name" required></label><label>Parent / guardian contact<input name="guardian_phone" required></label><label>Emergency contact<input name="emergency_contact"></label><label>Additional information<textarea name="additional_info"></textarea></label><label><input type="checkbox" required> I confirm that the information provided is accurate and consent to its use for this application demonstration.</label><button class="btn primary" type="submit">Submit application</button></form></div></section>`);
 const form=document.getElementById("fullApplyForm"), sel=document.getElementById("applyProgramme");
 api("/programmes").then(items=>{sel.innerHTML=items.map(p=>`<option value="${p.id}">${esc(p.name)} — tuition ₹${formatINR(p.fee_yearly)}/year</option>`).join("");}).catch(e=>{sel.innerHTML='<option value="">Unable to load programmes</option>';});
 form.onsubmit=async e=>{e.preventDefault();const f=new FormData(form);const profile_data={};for(const [k,v] of f.entries())if(!["programme_id","academic_percentage","subjects","category"].includes(k))profile_data[k]=v;try{const result=await api("/applications",{method:"POST",body:JSON.stringify({programme_id:Number(f.get("programme_id")),academic_percentage:Number(f.get("academic_percentage")),subjects:String(f.get("subjects")||"").split(",").map(x=>x.trim()).filter(Boolean),category:f.get("category"),profile_data})});document.getElementById("applyMessage").innerHTML=`<div class="notice success">Application ${esc(result.application_no)} created successfully.</div><div class="notice">Application submission does not confirm eligibility, admission or a scholarship award. Academic qualifications and entrance examination evidence remain subject to verification.</div><a class="btn primary" href="#/applicant">View applicant portal</a>`;}catch(err){document.getElementById("applyMessage").innerHTML=`<p class="error-text">${esc(err.message)}</p>`;}};
}


async function institutionalHub() {
  const modules = [
    ["academics","Academic Operations","Curriculum resources, academic notices and programme records."],
    ["student-services","Student Services","Student support and service-request records."],
    ["finance","Finance Office","Fee notices, scholarship information and finance cases."],
    ["campus","Campus Operations","Facilities, hostel, transport and maintenance information."],
    ["research","Research & Innovation","Research projects, centres and innovation announcements."],
    ["placements","Career & Placement","Career notices, internships and recruiter records."],
    ["governance","Governance & Quality","Policies, quality assurance and governance notices."]
  ];
  app.innerHTML = `${nav()}<main class="wrap section">
    <div class="eyebrow">ARYA UNIVERSITY PLATFORM</div>
    <h1>University Services</h1>
    <p class="lead">A connected foundation for academic, student, finance, campus, research, career and governance operations.</p>
    <div class="notice">This public edition includes configurable, role-controlled institutional records. It is not yet a complete student information system or ERP, and external service providers are not connected.</div>
    <div class="grid cards">${modules.map(([key,name,desc])=>`<article class="card"><div class="eyebrow">${esc(key.replaceAll("-"," "))}</div><h3>${esc(name)}</h3><p>${esc(desc)}</p><a class="btn light" href="#/institutional/${esc(key)}">Explore module</a></article>`).join("")}</div>
    <div id="institutionalRecords" class="section"></div>
  </main>${footer()}`;
}

async function institutionalModule(module) {
  const names = {academics:"Academic Operations","student-services":"Student Services",finance:"Finance Office",campus:"Campus Operations",research:"Research & Innovation",placements:"Career & Placement",governance:"Governance & Quality"};
  if (!names[module]) { institutionalHub(); return; }
  app.innerHTML = `${nav()}<main class="wrap section"><a href="#/institutional">← All university services</a><div class="eyebrow">INSTITUTIONAL MODULE</div><h1>${esc(names[module])}</h1><p class="lead">Published institutional records and notices.</p><div id="moduleRecords"><p>Loading records…</p></div></main>${footer()}`;
  try {
    const records = await api(`/institutional/${encodeURIComponent(module)}`);
    const host = document.getElementById("moduleRecords");
    host.innerHTML = records.length ? `<div class="grid cards">${records.map(r=>`<article class="card"><div class="eyebrow">${esc(r.status)}</div><h3>${esc(r.title)}</h3><p>${esc(Object.entries(r.data||{}).map(([k,v])=>`${k}: ${typeof v==="string"?v:JSON.stringify(v)}`).join(" · "))}</p></article>`).join("")}</div>` : `<div class="notice">No published records yet. Authorised university staff can add records after signing in.</div>`;
  } catch (e) {
    document.getElementById("moduleRecords").innerHTML = `<p class="error-text">${esc(e.message)}</p>`;
  }
}



async function studentPortal() {
  app.innerHTML = `${nav()}<main class="wrap section"><div class="eyebrow">STUDENT INFORMATION SYSTEM</div><h1>Student Portal</h1><p class="lead">Your academic profile, attendance, timetable, examinations, published transcript and degree progress.</p><div id="studentSummary">Loading your academic information…</div><section class="section"><h2>Learning Hub</h2><p class="muted">Published course materials, assignments and quizzes for your enrolled courses.</p><div id="learningHub"><div class="notice">Loading your course learning spaces…</div></div></section><section class="section"><h2>Student support</h2><form id="studentSupportForm" class="card"><label>Category<select name="category"><option>Academic</option><option>Finance</option><option>Hostel</option><option>Transport</option><option>IT Support</option><option>General</option></select></label><label>Subject<input name="subject" required maxlength="180"></label><label>Description<textarea name="description" required maxlength="5000"></textarea></label><button class="btn primary" type="submit">Submit support request</button><div id="supportMessage"></div></form></section></main>${footer()}`;
  try {
    const [d, exams, transcript, audit] = await Promise.all([
      api("/sis/me"), api("/sis/exams").catch(()=>[]), api("/sis/transcript").catch(()=>({records:[],summary:{}})), api("/sis/degree-audit").catch(()=>null)
    ]);
    const attendance = d.attendance.percentage == null ? "No attendance records yet" : `${d.attendance.percentage}% (${d.attendance.present}/${d.attendance.total})`;
    document.getElementById("studentSummary").innerHTML = `<div class="grid cards"><article class="card"><div class="eyebrow">ATTENDANCE</div><h2>${esc(attendance)}</h2></article><article class="card"><div class="eyebrow">ENROLLED COURSES</div><h2>${d.courses.length}</h2></article><article class="card"><div class="eyebrow">PUBLISHED RESULTS</div><h2>${d.published_results.length}</h2></article></div><h2 class="section">My Courses</h2>${d.courses.length?`<div class="grid cards">${d.courses.map(c=>`<article class="card"><div class="eyebrow">${esc(c.code)} · ${esc(c.credits)} credits</div><h3>${esc(c.title)}</h3><p>${esc(c.term)} · ${esc(c.status)}</p></article>`).join("")}</div>`:'<div class="notice">No course enrolments have been added to your account.</div>'}<h2 class="section">Assessment Results</h2>${d.published_results.length?`<div class="table-wrap"><table><thead><tr><th>Course</th><th>Assessment</th><th>Score</th></tr></thead><tbody>${d.published_results.map(x=>`<tr><td>${esc(x.course)}</td><td>${esc(x.assessment)}</td><td>${esc(x.score)} / ${esc(x.maximum_score)}</td></tr>`).join("")}</tbody></table></div>`:'<div class="notice">No assessment results have been published.</div>'}<h2 class="section">Examination Schedule</h2>${exams.length?`<div class="table-wrap"><table><thead><tr><th>Exam</th><th>Course</th><th>Date</th><th>Time</th><th>Room</th></tr></thead><tbody>${exams.map(x=>`<tr><td>${esc(x.exam_name)}</td><td>${esc(x.course_code)} · ${esc(x.course)}</td><td>${esc(x.exam_date)}</td><td>${esc(x.start_time)}–${esc(x.end_time)}</td><td>${esc(x.room)}</td></tr>`).join("")}</tbody></table></div>`:'<div class="notice">No examinations have been scheduled for your enrolled courses.</div>'}<h2 class="section">Officially Published Transcript</h2><div class="grid cards"><article class="card"><div class="eyebrow">CGPA</div><h2>${transcript.summary.cgpa ?? "—"}</h2></article><article class="card"><div class="eyebrow">CREDITS EARNED</div><h2>${transcript.summary.credits_earned ?? 0}</h2></article><article class="card"><div class="eyebrow">PUBLISHED COURSES</div><h2>${transcript.summary.published_courses ?? 0}</h2></article></div>${transcript.records.length?`<div class="table-wrap"><table><thead><tr><th>Course</th><th>Term</th><th>Score</th><th>Grade</th><th>Credits</th></tr></thead><tbody>${transcript.records.map(x=>`<tr><td>${esc(x.course_code)} · ${esc(x.course)}</td><td>${esc(x.academic_term)}</td><td>${esc(x.percentage)}%</td><td>${esc(x.letter_grade)}</td><td>${esc(x.credits_earned)}</td></tr>`).join("")}</tbody></table></div>`:'<div class="notice">No final grades have been published to your transcript yet.</div>'}<h2 class="section">Degree Progress</h2>${audit?`<div class="card"><p><strong>${esc(audit.credits_earned)} / ${esc(audit.minimum_credits)} credits</strong> completed · ${esc(audit.credits_remaining)} remaining</p><div class="progress"><span style="width:${Math.min(100,audit.credits_earned/audit.minimum_credits*100)}%"></span></div><p>CGPA: ${audit.cgpa ?? "Not available"} · Minimum CGPA: ${audit.minimum_cgpa}</p><p>${audit.eligible_for_completion?"Requirements currently appear satisfied, subject to registrar approval.":"Continue completing programme requirements. This is an advisory audit."}</p></div>`:'<div class="notice">Degree audit will appear once your programme is associated with your student record.</div>'}`;
    await renderStudentLearningHub(d.courses);
  } catch(e) { document.getElementById("studentSummary").innerHTML = `<p class="error-text">${esc(e.message)}</p>`; }
  const form=document.getElementById("studentSupportForm");
  form.onsubmit=async e=>{e.preventDefault();const f=new FormData(form);try{const result=await api("/student-services/requests",{method:"POST",body:JSON.stringify(Object.fromEntries(f.entries()))});document.getElementById("supportMessage").innerHTML=`<div class="notice success">Request #${result.id} submitted.</div>`;form.reset();}catch(err){document.getElementById("supportMessage").innerHTML=`<p class="error-text">${esc(err.message)}</p>`;}};
}

async function renderStudentLearningHub(courses) {
  const host = document.getElementById("learningHub");
  if (!host) return;
  if (!courses.length) { host.innerHTML = '<div class="notice">Learning spaces will appear after course enrolment.</div>'; return; }
  const sections = await Promise.all(courses.map(async course => {
    const [resources, assignments, quizzes] = await Promise.all([
      api(`/lms/resources?course_id=${course.course_id}`).catch(()=>[]),
      api(`/lms/assignments?course_id=${course.course_id}`).catch(()=>[]),
      api(`/lms/quizzes?course_id=${course.course_id}`).catch(()=>[])
    ]);
    return `<article class="card"><div class="eyebrow">${esc(course.code)} · ${esc(course.credits)} credits</div><h3>${esc(course.title)}</h3>
      <h4>Course materials</h4>${resources.length ? `<ul>${resources.map(x=>`<li><a href="${esc(x.url)}" target="_blank" rel="noopener noreferrer">${esc(x.title)}</a> — ${esc(x.type)}</li>`).join("")}</ul>` : '<p class="muted">No published materials yet.</p>'}
      <h4>Assignments</h4>${assignments.length ? assignments.map(x=>`<div class="notice"><strong>${esc(x.title)}</strong><p>${esc(x.instructions)}</p><p>Due: ${esc(x.due_at || "Not specified")} · ${esc(x.max_score)} points</p><form class="lms-submit-form" data-assignment="${x.id}"><label>Submission text<textarea name="text" rows="3" maxlength="30000" required></textarea></label><button class="btn primary" type="submit">Submit assignment</button><span class="lms-feedback" aria-live="polite"></span></form></div>`).join("") : '<p class="muted">No published assignments.</p>'}
      <h4>Quizzes</h4>${quizzes.length ? quizzes.map(x=>`<div class="notice"><strong>${esc(x.title)}</strong> · ${esc(x.question_count)} questions <button class="btn light lms-quiz-start" data-quiz="${x.id}" type="button">Start quiz</button></div>`).join("") : '<p class="muted">No published quizzes.</p>'}
    </article>`;
  }));
  host.innerHTML = `<div class="grid cards">${sections.join("")}</div>`;
  host.querySelectorAll(".lms-submit-form").forEach(form => form.addEventListener("submit", async event => {
    event.preventDefault(); const button=form.querySelector("button"); const feedback=form.querySelector(".lms-feedback"); button.disabled=true;
    try { const text=new FormData(form).get("text"); const result=await api(`/lms/assignments/${form.dataset.assignment}/submissions`,{method:"POST",body:JSON.stringify({text})}); feedback.textContent=` Submitted successfully (#${result.id}).`; form.reset(); }
    catch(error) { feedback.textContent=` ${error.message}`; }
    finally { button.disabled=false; }
  }));
  host.querySelectorAll(".lms-quiz-start").forEach(button => button.addEventListener("click", async () => {
    button.disabled=true;
    try {
      const quiz=await api(`/lms/quizzes/${button.dataset.quiz}`);
      const answers={};
      for (const q of quiz.questions) {
        const choice=window.prompt(`${q.prompt}\n${q.options.map((o,i)=>`${i+1}. ${o}`).join("\n")}\nEnter the option number:`);
        if (choice===null) { button.disabled=false; return; }
        const selected=Number(choice)-1;
        if (!Number.isInteger(selected)||selected<0||selected>=q.options.length) throw new Error("Invalid option selected.");
        answers[String(q.id)]=selected;
      }
      const result=await api(`/lms/quizzes/${quiz.id}/attempts`,{method:"POST",body:JSON.stringify({answers})});
      button.textContent=`Score: ${result.score}/${result.maximum_score}`;
    } catch(error) { button.textContent=error.message; button.disabled=false; }
  }));
}



async function renderV7Hub() {
  if (!token()) { location.hash = '#/login'; return; }
  app.innerHTML = `<section class="section"><div class="wrap"><span class="eyebrow">Arya University Public Demonstration Edition</span><h1 class="title">Institutional command workspace</h1><p class="muted">Campus services, research, quality assurance, careers and institutional workflows.</p><div id="v7metrics" class="grid cards"></div><div class="grid cards" style="margin-top:24px"><div class="card"><h3>Submit a service request</h3><form id="v7workflow" class="form"><label>Category</label><select name="category"><option>Academic</option><option>IT Support</option><option>Facilities</option><option>Student Services</option><option>Administration</option></select><label>Title</label><input name="title" required maxlength="220"><label>Description</label><textarea name="description" rows="3"></textarea><button class="btn primary" style="margin-top:14px">Submit request</button></form><p id="v7workflowmsg" class="muted"></p></div><div class="card"><h3>Campus facility booking</h3><form id="v7booking" class="form"><label>Facility</label><input name="facility" placeholder="Seminar Hall A" required><label>Start (ISO date/time)</label><input name="start_at" placeholder="2026-12-01T10:00" required><label>End (ISO date/time)</label><input name="end_at" placeholder="2026-12-01T11:00" required><label>Purpose</label><input name="purpose"><button class="btn primary" style="margin-top:14px">Request booking</button></form><p id="v7bookingmsg" class="muted"></p></div><div class="card"><h3>Career opportunities</h3><div id="v7opportunities" class="muted">Loading opportunities…</div></div><div class="card"><h3>My requests</h3><div id="v7requests" class="muted">Loading requests…</div></div></div></div></section>`;
  const metricNode=document.getElementById('v7metrics');
  if(['admin','officer'].includes(currentRole())) { try { const m=await api('/v7/admin/command-centre'); metricNode.innerHTML=Object.entries(m).filter(([k,v])=>typeof v==='number').map(([k,v])=>`<div class="card"><span class="muted">${esc(k.replaceAll('_',' '))}</span><h2>${v}</h2></div>`).join(''); } catch(e) { metricNode.innerHTML=`<div class="notice">${esc(e.message)}</div>`; } }
  document.getElementById('v7workflow').addEventListener('submit',async e=>{e.preventDefault();const d=Object.fromEntries(new FormData(e.currentTarget));try{const r=await api('/v7/workflows',{method:'POST',body:JSON.stringify(d)});document.getElementById('v7workflowmsg').textContent=`Request #${r.id} submitted.`;e.currentTarget.reset();loadRequests();}catch(err){document.getElementById('v7workflowmsg').textContent=err.message;}});
  document.getElementById('v7booking').addEventListener('submit',async e=>{e.preventDefault();const d=Object.fromEntries(new FormData(e.currentTarget));try{const r=await api('/v7/campus/facilities/bookings',{method:'POST',body:JSON.stringify(d)});document.getElementById('v7bookingmsg').textContent=`Booking request #${r.id} created (${r.status}).`;e.currentTarget.reset();}catch(err){document.getElementById('v7bookingmsg').textContent=err.message;}});
  async function loadRequests(){try{const rows=await api('/v7/workflows');document.getElementById('v7requests').innerHTML=rows.slice(0,8).map(x=>`<p><strong>${esc(x.title)}</strong><br><small>${esc(x.category)} · ${esc(x.status)}</small></p>`).join('')||'No requests yet.';}catch(e){document.getElementById('v7requests').textContent=e.message;}}
  try{const rows=await api('/v7/careers/opportunities');document.getElementById('v7opportunities').innerHTML=rows.slice(0,8).map(x=>`<p><strong>${esc(x.title)}</strong><br><small>${esc(x.employer)} · ${esc(x.opportunity_type)}</small></p>`).join('')||'No published opportunities.';}catch(e){document.getElementById('v7opportunities').textContent=e.message;}
  await loadRequests();
}


async function renderV9Governance() {
  if (!token()) { location.hash = '#/login'; return; }
  app.innerHTML = `<section class="section"><div class="wrap"><span class="eyebrow">ARYA UNIVERSITY · V9 GOVERNANCE</span><h1 class="title">Institutional governance centre</h1><p class="lead">Procurement controls, research outputs, institutional risk and account security.</p><div id="v9metrics" class="grid cards"></div><div class="grid cards" style="margin-top:24px"><div class="card"><h3>Register vendor</h3><form id="v9vendor" class="form"><label>Vendor name</label><input name="name" required maxlength="180"><label>Vendor code</label><input name="vendor_code" required maxlength="60"><label>Category</label><input name="category" value="General"><label>Contact email</label><input name="contact_email" type="email"><button class="btn primary">Create vendor</button></form><p id="v9vendormsg" class="muted"></p></div><div class="card"><h3>Institutional risk register</h3><form id="v9risk" class="form"><label>Risk title</label><input name="title" required><label>Domain</label><select name="domain"><option>Academic</option><option>Financial</option><option>Technology</option><option>Campus</option><option>Compliance</option><option>Reputation</option></select><label>Likelihood (1–5)</label><input name="likelihood" type="number" min="1" max="5" value="2"><label>Impact (1–5)</label><input name="impact" type="number" min="1" max="5" value="3"><label>Mitigation</label><textarea name="mitigation"></textarea><button class="btn primary">Record risk</button></form><p id="v9riskmsg" class="muted"></p></div><div class="card"><h3>Research publication</h3><form id="v9publication" class="form"><label>Title</label><input name="title" required><label>Venue</label><input name="venue"><label>DOI</label><input name="doi"><label>Publication year</label><input name="publication_year" type="number" min="1900" max="2100" required><button class="btn primary">Add publication</button></form><p id="v9publicationmsg" class="muted"></p></div><div class="card"><h3>Session security</h3><p class="muted">Revoke all current access tokens. You will need to sign in again on every device.</p><button id="v9revoke" class="btn">Revoke my sessions</button><p id="v9revokemsg" class="muted"></p></div></div><div class="grid cards" style="margin-top:24px"><div class="card"><h3>Purchase orders</h3><div id="v9orders" class="muted">Loading…</div></div><div class="card"><h3>Institutional risks</h3><div id="v9risks" class="muted">Loading…</div></div></div></div></section>`;
  const role=currentRole();
  const metric=document.getElementById('v9metrics');
  if(['admin','officer'].includes(role)){try{const m=await api('/v9/command-centre');metric.innerHTML=Object.entries(m).filter(([k,v])=>typeof v==='number').map(([k,v])=>`<div class="card"><span class="muted">${esc(k.replaceAll('_',' '))}</span><h2>${v}</h2></div>`).join('');}catch(e){metric.textContent=e.message;}}
  const bindForm=async(id,path,msgId)=>{const form=document.getElementById(id);form.addEventListener('submit',async e=>{e.preventDefault();const data=Object.fromEntries(new FormData(form));try{const r=await api(path,{method:'POST',body:JSON.stringify(data)});document.getElementById(msgId).textContent=`Saved successfully (#${r.id||r.vendor_code||'record'}).`;form.reset();}catch(err){document.getElementById(msgId).textContent=err.message;}});};
  if(['admin','officer'].includes(role)) bindForm('v9vendor','/v9/procurement/vendors','v9vendormsg'); else document.getElementById('v9vendor').closest('.card').hidden=true;
  if(['admin','officer'].includes(role)) bindForm('v9risk','/v9/risks','v9riskmsg'); else document.getElementById('v9risk').closest('.card').hidden=true;
  if(['admin','faculty'].includes(role)) bindForm('v9publication','/v9/research/publications','v9publicationmsg'); else document.getElementById('v9publication').closest('.card').hidden=true;
  document.getElementById('v9revoke').addEventListener('click',async()=>{try{await api('/v9/security/revoke-my-sessions',{method:'POST'});localStorage.removeItem('arya_university_token');localStorage.removeItem('arya_university_role');document.getElementById('v9revokemsg').textContent='Sessions revoked. Redirecting to sign in.';location.hash='#/login';}catch(e){document.getElementById('v9revokemsg').textContent=e.message;}});
  try{const rows=await api('/v9/procurement/purchase-orders');document.getElementById('v9orders').innerHTML=rows.slice(0,10).map(x=>`<p><strong>${esc(x.order_number)}</strong><br><small>${esc(x.department)} · ${esc(x.status)} · ${esc(x.currency)} ${x.amount}</small></p>`).join('')||'No purchase orders yet.';}catch(e){document.getElementById('v9orders').textContent=e.message;}
  if(['admin','officer'].includes(role)){try{const rows=await api('/v9/risks');document.getElementById('v9risks').innerHTML=rows.slice(0,10).map(x=>`<p><strong>${esc(x.title)}</strong><br><small>${esc(x.domain)} · Risk score ${x.risk_score}/25</small></p>`).join('')||'No risks recorded.';}catch(e){document.getElementById('v9risks').textContent=e.message;}}else document.getElementById('v9risks').textContent='Restricted to authorized governance roles.';
}


async function renderV91Command() {
  if (!token() || !['admin','officer'].includes(currentRole())) { location.hash='#/login'; return; }
  app.innerHTML = `<section class="section"><div class="wrap"><span class="eyebrow">ARYA UNIVERSITY · PUBLIC DEMONSTRATION EDITION</span><h1 class="title">Finance, procurement & intelligence</h1><p class="lead">Controlled financial journals, department budgets, procurement payment controls, institutional knowledge and AI quality evidence.</p>
  <div class="grid cards">
  <div class="card"><h3>Create department budget</h3><form id="v91budget" class="form"><label>Budget code</label><input name="code" required><label>Department</label><input name="department" required><label>Fiscal year</label><input name="fiscal_year" placeholder="2026-27" required><label>Allocation (INR)</label><input name="allocated_amount" type="number" min="0.01" step="0.01" required><button class="btn primary">Save budget</button></form><p id="v91budgetmsg" class="muted"></p></div>
  <div class="card"><h3>Post balanced journal</h3><form id="v91journal" class="form"><label>Description</label><input name="description" required><label>Debit account code</label><input name="debit_code" value="1000" required><label>Debit account name</label><input name="debit_name" value="Cash/Bank" required><label>Credit account code</label><input name="credit_code" value="4000" required><label>Credit account name</label><input name="credit_name" value="Income" required><label>Amount</label><input name="amount" type="number" min="0.01" step="0.01" required><button class="btn primary">Post journal</button></form><p id="v91journalmsg" class="muted"></p></div>
  <div class="card"><h3>Create chart-of-accounts entry</h3><form id="v92account" class="form"><label>Account code</label><input name="account_code" required><label>Account name</label><input name="account_name" required><label>Account type</label><select name="account_type"><option value="asset">Asset</option><option value="liability">Liability</option><option value="equity">Equity</option><option value="revenue">Revenue</option><option value="expense">Expense</option></select><button class="btn primary">Create account</button></form><p id="v92accountmsg" class="muted"></p></div>
  <div class="card"><h3>Record AI evaluation</h3><form id="v91ai" class="form"><label>Evaluation suite</label><input name="evaluation_suite" placeholder="RAG-faithfulness-v1" required><label>Metric</label><input name="metric" placeholder="faithfulness" required><label>Score (0–1)</label><input name="score" type="number" min="0" max="1" step="0.001" required><label>Sample size</label><input name="sample_size" type="number" min="1" required><label>Notes</label><textarea name="notes"></textarea><button class="btn primary">Record evaluation</button></form><p id="v91aimsg" class="muted"></p></div>
  </div>
  <div class="grid cards" style="margin-top:24px"><div class="card"><h3>Income statement</h3><label>Fiscal year <input id="institutionalFiscalYear" type="number" value="2026" min="2000" max="2200"></label><button id="loadInstitutionalIncome" class="btn light" type="button">Load report</button><div id="institutionalIncomeReport" class="muted">Report not loaded.</div></div><div class="card"><h3>Procurement payment register</h3><div id="institutionalPayments" class="muted">Loading…</div></div><div class="card"><h3>Chart of accounts</h3><div id="v92accounts" class="muted">Loading…</div></div><div class="card"><h3>Trial balance</h3><div id="v92trialbalance" class="muted">Loading…</div></div><div class="card"><h3>Institutional knowledge retrieval</h3><form id="v92retrieve" class="form"><label>Ask the published knowledge base</label><input name="q" maxlength="1000" required><button class="btn primary">Retrieve evidence</button></form><div id="v92retrieval" class="muted"></div></div><div class="card"><h3>Budget register</h3><div id="v91budgets" class="muted">Loading…</div></div><div class="card"><h3>Journal register</h3><div id="v91journals" class="muted">Loading…</div></div><div class="card"><h3>AI evaluation evidence</h3><div id="v91evals" class="muted">Loading…</div></div><div class="card"><h3>Audit chain integrity</h3><div id="v91audit" class="muted">Checking…</div></div></div></div></section>`;
  const bind=async(id,path,msg,transform)=>{const form=document.getElementById(id);form.addEventListener('submit',async e=>{e.preventDefault();const data=Object.fromEntries(new FormData(form));try{const payload=transform?transform(data):data;const r=await api(path,{method:'POST',body:JSON.stringify(payload)});document.getElementById(msg).textContent=`Recorded successfully (${r.journal_number||r.code||r.id||'record'}).`;form.reset();}catch(err){document.getElementById(msg).textContent=err.message;}});};
  await bind('v91budget','/v9.1/finance/budgets','v91budgetmsg');
  await bind('v92account','/v9.2/finance/accounts','v92accountmsg');
  document.getElementById('v92retrieve').addEventListener('submit',async e=>{e.preventDefault();const q=new FormData(e.currentTarget).get('q');const box=document.getElementById('v92retrieval');box.textContent='Searching published evidence…';try{const r=await api('/v9.2/ai/retrieve?q='+encodeURIComponent(q));box.innerHTML=r.abstain?'<p>No sufficiently relevant source found. Please verify with an authorised office.</p>':r.results.map(x=>`<p><strong>${esc(x.title)}</strong><br><small>${esc(x.category)} · relevance ${x.relevance} · coverage ${(x.coverage*100).toFixed(0)}%</small><br>${esc(x.content.slice(0,500))}</p>`).join('');}catch(err){box.textContent=err.message;}});
  await bind('v91ai','/v9.1/ai/evaluations','v91aimsg');
  await bind('v91journal','/v9.2/finance/journals','v91journalmsg',d=>({description:d.description,lines:[{account_code:d.debit_code,account_name:d.debit_name,debit:Number(d.amount),credit:0},{account_code:d.credit_code,account_name:d.credit_name,debit:0,credit:Number(d.amount)}]}));
  document.getElementById('loadInstitutionalIncome').addEventListener('click',async()=>{const year=document.getElementById('institutionalFiscalYear').value;const box=document.getElementById('institutionalIncomeReport');box.textContent='Loading report…';try{const r=await api('/institutional/finance/income-statement?fiscal_year='+encodeURIComponent(year));box.innerHTML=`<p>Revenue: ₹${Number(r.revenue).toLocaleString('en-IN')}</p><p>Expenses: ₹${Number(r.expenses).toLocaleString('en-IN')}</p><strong>${r.surplus_or_deficit>=0?'Surplus':'Deficit'}: ₹${Math.abs(Number(r.surplus_or_deficit)).toLocaleString('en-IN')}</strong>`;}catch(e){box.textContent=e.message;}});
  try{const rows=await api('/institutional/procurement/payments');document.getElementById('institutionalPayments').innerHTML=rows.slice(0,12).map(x=>`<p><strong>${esc(x.payment_reference)}</strong><br><small>Invoice #${x.invoice_id} · ₹${Number(x.amount).toLocaleString('en-IN')} · ${esc(x.status)}</small></p>`).join('')||'No demonstration payments recorded.';}catch(e){document.getElementById('institutionalPayments').textContent=e.message;}
  try{const rows=await api('/v9.2/finance/accounts');document.getElementById('v92accounts').innerHTML=rows.slice(0,20).map(x=>`<p><strong>${esc(x.account_code)}</strong> · ${esc(x.account_name)}<br><small>${esc(x.account_type)} · normal ${esc(x.normal_balance)}</small></p>`).join('')||'No accounts configured.';}catch(e){document.getElementById('v92accounts').textContent=e.message;}
  try{const r=await api('/v9.2/finance/trial-balance');document.getElementById('v92trialbalance').innerHTML=`<strong>${r.balanced?'Balanced':'Out of balance'}</strong><p>Debit ₹${Number(r.total_debit_balances).toLocaleString('en-IN')}<br>Credit ₹${Number(r.total_credit_balances).toLocaleString('en-IN')}</p>`;}catch(e){document.getElementById('v92trialbalance').textContent=e.message;}
  try{const rows=await api('/v9.1/finance/budgets');document.getElementById('v91budgets').innerHTML=rows.slice(0,12).map(x=>`<p><strong>${esc(x.code)}</strong><br><small>${esc(x.department)} · ${esc(x.fiscal_year)} · ₹${Number(x.allocated_amount).toLocaleString('en-IN')}</small></p>`).join('')||'No budgets recorded.';}catch(e){document.getElementById('v91budgets').textContent=e.message;}
  try{const rows=await api('/v9.1/finance/journals');document.getElementById('v91journals').innerHTML=rows.slice(0,10).map(x=>`<p><strong>${esc(x.journal_number)}</strong><br><small>${esc(x.description)} · ${x.lines.length} lines</small></p>`).join('')||'No journals posted.';}catch(e){document.getElementById('v91journals').textContent=e.message;}
  try{const rows=await api('/v9.1/ai/evaluations');document.getElementById('v91evals').innerHTML=rows.slice(0,10).map(x=>`<p><strong>${esc(x.evaluation_suite)} · ${esc(x.metric)}</strong><br><small>${(x.score*100).toFixed(1)}% · n=${x.sample_size}</small></p>`).join('')||'No evaluation evidence recorded.';}catch(e){document.getElementById('v91evals').textContent=e.message;}
  try{const r=await api('/v9.1/governance/audit/verify');document.getElementById('v91audit').innerHTML=`<strong>${r.valid?'Integrity check passed':'Integrity check failed'}</strong><p class="muted">${r.entries_verified} entries verified</p>`;}catch(e){document.getElementById('v91audit').textContent=e.message;}
}

