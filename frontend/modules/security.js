function securityPage(){
 if(!token()){location.hash='#/login';return;}
 layout(`<section class="section"><div class="wrap"><h1>Account security</h1><p>Optional authenticator MFA. Use a demo account only. Keep your authenticator backup; recovery is not implemented.</p><form id="mfaForm"><label>Password<input type="password" id="mfaPassword" required></label><button type="button" id="mfaSetup">Generate setup secret</button><output id="mfaSecret"></output><label>Authenticator code<input id="mfaCode" inputmode="numeric" maxlength="6"></label><button type="submit">Enable MFA</button><p id="mfaStatus" role="status"></p></form></div></section>`);
 const request=(path)=>api('/auth/mfa/'+path,{method:'POST',body:JSON.stringify({password:document.getElementById('mfaPassword').value,otp:document.getElementById('mfaCode').value})});
 document.getElementById('mfaSetup').onclick=async()=>{try{const r=await request('setup');document.getElementById('mfaSecret').textContent='Enter this secret manually in your authenticator: '+r.secret;}catch(e){document.getElementById('mfaStatus').textContent=e.message;}};
 document.getElementById('mfaForm').onsubmit=async e=>{e.preventDefault();try{await request('confirm');logout();}catch(err){document.getElementById('mfaStatus').textContent=err.message;}};
}
