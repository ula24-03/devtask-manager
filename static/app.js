const el = id => document.getElementById(id);
let tasks = [];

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

        select.value = task.status;
        select.onchange = ()=>run(async()=>{
            await api("/api/tasks/"+task.id,"PATCH",{status:select.value});
            await load();
        });

        const edit = document.createElement("button");
        edit.textContent = "Edit";
        edit.onclick = ()=>run(async()=>{
            const value = prompt("Task title",task.title);
            if(value===null) return;
            await api("/api/tasks/"+task.id,"PATCH",{title:value});
            await load();
        });

        const remove = document.createElement("button");
        remove.className = "delete";
        remove.textContent = "Delete";
        remove.onclick = ()=>run(async()=>{
            if(!confirm("Delete this task?")) return;
            await api("/api/tasks/"+task.id,"DELETE");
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

el("task-form").onsubmit = event=>{
    event.preventDefault();
    run(async()=>{
        await api("/api/tasks","POST",{
            title:el("title").value,
            description:el("description").value,
            priority:el("priority").value
        });
        el("task-form").reset();
        await load();
    });
};

el("search").oninput = render;
el("filter").onchange = render;
run(load);
