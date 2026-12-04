const el = id => document.getElementById(id);
let tasks = [];
let editingId = null;

async function api(path, method="GET", data=null){
    const options = {method};
    if(data !== null){
        options.headers = {"Content-Type":"application/json"};
        options.body = JSON.stringify(data);
    }
    const response = await fetch(path, options);
    const result = await response.json();
    if(!response.ok) throw new Error(result.error || "Request failed");
    return result;
}

async function run(action){
    try{
        await action();
        el("message").textContent = "";
    }catch(error){
        el("message").textContent = error.message;
    }
}

function render(){
    el("total").textContent = tasks.length;
    ["pending","progress","done"].forEach(status=>{
        el(status).textContent = tasks.filter(t=>t.status===status).length;
    });

    const search = el("search").value.toLowerCase();
    const filter = el("filter").value;
    const container = el("tasks");
    container.replaceChildren();

    const filtered = tasks.filter(t=>
        (t.title+" "+t.description).toLowerCase().includes(search)
        && (filter==="all" || t.status===filter)
        && (el("priority-filter").value==="all" || t.priority===el("priority-filter").value)
    );

    if(!filtered.length){
        container.textContent = "No tasks found.";
    }

    filtered.forEach(task=>{
        const card = document.createElement("div");
        card.className = "task "+task.priority;

        const title = document.createElement("h3");
        title.textContent = task.title;

        const desc = document.createElement("p");
        desc.textContent = task.description;

        const meta = document.createElement("p");
        meta.textContent = "Priority: "+task.priority;

        const actions = document.createElement("div");
        actions.className = "actions";

        const select = document.createElement("select");
        [["pending","Pending"],["progress","In progress"],["done","Completed"]]
        .forEach(([value,label])=>{
            select.add(new Option(label,value));
        });

        select.setAttribute("aria-label", "Status for " + task.title);
        select.value = task.status;
        select.onchange = ()=>run(async()=>{
            await api("/api/tasks/"+task.id,"PATCH",{status:select.value});
            await load();
        });

        const edit = document.createElement("button");
        edit.textContent = "Edit";
        edit.onclick = () => {
            editingId = task.id;
            el("title").value = task.title;
            el("description").value = task.description;
            el("priority").value = task.priority;
            el("editor-heading").textContent = "Edit task";
            el("submit-task").textContent = "Save changes";
            el("cancel-edit").hidden = false;
            el("title").focus();
        };

        const remove = document.createElement("button");
        remove.className = "delete";
        remove.textContent = "Delete";
        remove.onclick = ()=>run(async()=>{
            if(!confirm("Delete this task?")) return;
            await api("/api/tasks/"+task.id,"DELETE");
            if (editingId === task.id) resetEditor();
            await load();
        });

        actions.append(select,edit,remove);
        card.append(title,desc,meta,actions);
        container.append(card);
    });
}

async function load(){
    tasks = await api("/api/tasks");
    render();
}

function resetEditor() {
    editingId = null;
    el("task-form").reset();
    el("editor-heading").textContent = "Create task";
    el("submit-task").textContent = "Add task";
    el("cancel-edit").hidden = true;
}
el("cancel-edit").onclick = () => {
    resetEditor();
    el("title").focus();
};
el("task-form").onsubmit = event=>{
    event.preventDefault();
    if (el("submit-task").disabled) return;
    const path = editingId === null ? "/api/tasks" : "/api/tasks/" + editingId;
    const method = editingId === null ? "POST" : "PATCH";
    const payload = {
        title: el("title").value,
        description: el("description").value,
        priority: el("priority").value
    };
    el("submit-task").disabled = true;
    run(async () => {
        try {
            await api(path, method, payload);
            resetEditor();
            await load();
        } finally {
            el("submit-task").disabled = false;
        }
    });
};

el("search").oninput = render;
el("filter").onchange = render;
el("priority-filter").onchange = render;
run(load);
