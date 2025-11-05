const api = '/api';
function $(id){return document.getElementById(id);}
function token(){return localStorage.getItem('token');}
function setToken(t){if(t)localStorage.setItem('token',t);else localStorage.removeItem('token');toggleUI();}

async function call(url, method='GET', body=null){
  const headers={'Content-Type':'application/json'};
  const t=token();if(t)headers['Authorization']='Bearer '+t;
  const res=await fetch(api+url,{method,headers,body:body?JSON.stringify(body):null});
  const data=await res.json().catch(()=>({}));
  if(!res.ok)throw data;return data;
}

async function register(){await call('/register','POST',{username:$('reg_user').value,password:$('reg_pass').value});alert('Registered');}
async function login(){
  const r=await call('/login','POST',{username:$('login_user').value,password:$('login_pass').value});
  setToken(r.token);
}
async function logout(){setToken(null);}
async function addTask(){await call('/tasks','POST',{title:$('task_title').value});$('task_title').value='';loadTasks();}
async function delTask(id){await call('/tasks/'+id,'DELETE');loadTasks();}
async function toggleComplete(id,checked){await call('/tasks/'+id,'PUT',{completed:checked});loadTasks();}
async function loadTasks(){
  const tasks=await call('/tasks','GET');const ul=$('tasks');ul.innerHTML='';
  tasks.forEach(t=>{
    const li=document.createElement('li');
    li.innerHTML=`<input type='checkbox' ${t.completed?'checked':''} onchange='toggleComplete(${t.id},this.checked)'> ${t.title} <button onclick='delTask(${t.id})'>X</button>`;
    ul.appendChild(li);
  });
}
function toggleUI(){
  if(token()){$('auth').style.display='none';$('app').style.display='block';loadTasks();}
  else{$('auth').style.display='block';$('app').style.display='none';}
}
window.onload=function(){
  $('register').onclick=register;$('login').onclick=login;$('logout').onclick=logout;$('add').onclick=addTask;toggleUI();
}
