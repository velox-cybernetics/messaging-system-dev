//*****IMPORTS*****
import * as settings from "./settings.js";


//*****CONVERSATION*****
//new id every page load, so a reload is a brand new customer to the system
export const CONVERSATION_ID = "test_" + crypto.randomUUID().replaceAll("-", "");


//*****PAGE PARTS*****
const thread = document.getElementById("thread");

const tray = document.getElementById("tray");

const compose_form = document.getElementById("compose-form");

const compose_text = document.getElementById("compose-text");

const file_input = document.getElementById("file-input");

const stream_status = document.getElementById("stream-status");

const conversation_note = document.getElementById("conversation-note");


//*****STATE*****
//files picked for the next message
let picked_files = [];

//messages waiting to be sent as POST requests, they go one at a time so the system gets them in the order they were sent
const outbox = [];

let posting = false;

//true while redis is being wiped, nothing gets sent till its done
let resetting = false;

//every reply in the thread, each with the user messages logged when it came in, its entry, and its info once that lands
export const system_responses = [];


//*****FILES*****
//same 4mb cap the site has, vercel refuses anything over 4.5mb
const FILE_MAX_BYTES = 4 * 1024 * 1024;


//*****ELEMENTS*****
//makes an element with its class and text, the thread and the tray are built out of these
export function make_element(tag, class_name, text){
    const element = document.createElement(tag);

    element.className = class_name;

    element.textContent = text;

    return element;
}


//*****RESET*****
//short line next to the icons, says what just happened or what to do next
export function show_note(text){
    conversation_note.textContent = text;
}

//wipes this id from redis then empties the thread, the id stays the same
export async function reset_conversation(){
    if(resetting){
        return;
    }

    //a message halfway out would get logged right after the wipe
    if(posting){
        show_note("still sending, try again");

        return;
    }

    resetting = true;

    show_note("resetting");

    try{
        const response = await fetch("/api/reset?id=" + CONVERSATION_ID, {"method": "POST"});

        if(response.ok){
            thread.textContent = "";

            system_responses.length = 0;

            show_note("reset done");
        }
        else{
            show_note("reset failed " + response.status);
        }
    }
    catch(error){
        console.error(error);

        show_note("reset failed, site unreachable");
    }

    resetting = false;
}


//*****ATTACHMENTS*****
//opens the file picker, the real input stays hidden
export function open_file_picker(){
    file_input.click();
}

//moves the picked files into the tray, the input gets cleared so the same file can be picked again
export function add_files(){
    for(let i = 0; i < file_input.files.length; i++){
        picked_files.push(file_input.files[i]);
    }

    file_input.value = "";

    draw_tray();
}

//takes one file back out, its spot in the list rides on the x button
export function remove_file(event){
    const index = event.target.dataset.index;

    //clicked the tray but not an x
    if(index === undefined){
        return;
    }

    picked_files.splice(Number(index), 1);

    draw_tray();
}

//redraws the tray, one chip per picked file with an x to drop it
function draw_tray(){
    tray.textContent = "";

    for(let i = 0; i < picked_files.length; i++){
        const chip = make_element("span", "chip", "");

        const remove_button = make_element("button", "chip-remove", "×");

        remove_button.type = "button";

        remove_button.dataset.index = String(i);

        remove_button.setAttribute("aria-label", "Remove " + picked_files[i].name);

        chip.appendChild(make_element("span", "chip-name", picked_files[i].name));

        chip.appendChild(remove_button);

        tray.appendChild(chip);
    }
}


//*****SENDING*****
//enter sends, shift enter makes a new line like every chat app
export function send_on_enter(event){
    if(event.key === "Enter" && !event.shiftKey){
        event.preventDefault();

        compose_form.requestSubmit();
    }
}

//shows the message in the thread right away, then lines it up to be sent as a POST request
export function send_message(event){
    event.preventDefault();

    //the text stays in the box, so just send it again after the reset
    if(resetting){
        return;
    }

    const text = compose_text.value.trim();

    //nothing typed and nothing picked, so nothing to send
    if(text === "" && picked_files.length === 0){
        return;
    }

    const status = add_user_entry(text, picked_files);

    outbox.push({"text": text, "files": picked_files, "status": status});

    picked_files = [];

    draw_tray();

    compose_text.value = "";

    post_outbox();
}

//sets the line under a sent message, failures show brighter
function show_status(status, text, failed){
    status.textContent = text;

    status.classList.toggle("is-failed", failed);
}

//sends the waiting messages as POST requests oldest first, each one waits till the last one got its answer
async function post_outbox(){
    //already running, the loop below gets to the new one
    if(posting){
        return;
    }

    posting = true;

    while(outbox.length > 0){
        const message = outbox.shift();

        const webhook_url = localStorage.getItem(settings.WEBHOOK_URL_KEY);

        if(webhook_url === null || webhook_url === ""){
            show_status(message.status, "not sent, no webhook url in settings", true);

            continue;
        }

        show_status(message.status, "sending", false);

        try{
            //*****ATTACHMENTS*****
            //every file goes up to the site first, then rides along as a url in the same shape blooio sends
            const attachments = [];

            let upload_problem = "";

            for(let i = 0; i < message.files.length; i++){
                const file = message.files[i];

                let file_type = file.type;

                //the browser leaves it blank when it cant tell
                if(file_type === ""){
                    file_type = "application/octet-stream";
                }

                if(file.size > FILE_MAX_BYTES){
                    upload_problem = "not sent, " + file.name + " is over 4mb";

                    break;
                }

                const upload = await fetch("/api/file", {"method": "POST", "headers": {"Content-Type": file_type}, "body": file});

                if(!upload.ok){
                    upload_problem = "not sent, " + file.name + " upload failed " + upload.status;

                    break;
                }

                const uploaded = await upload.json();

                //full url so the system can open it from anywhere, caption is always null since the site has no per file captions
                attachments.push({"url": location.origin + uploaded.path, "media_type": file_type, "size": file.size, "caption": null});
            }

            //one file didnt make it, so the whole message stays here
            if(upload_problem !== ""){
                show_status(message.status, upload_problem, true);

                continue;
            }


            //*****POST*****
            const packet = {"id": CONVERSATION_ID, "text": message.text, "attachments": attachments};

            const response = await fetch(webhook_url, {"method": "POST", "headers": {"Content-Type": "application/json"}, "body": JSON.stringify(packet)});

            if(response.ok){
                show_status(message.status, "sent " + response.status, false);
            }
            else{
                show_status(message.status, "failed " + response.status, true);
            }
        }
        catch(error){
            //a bad url, the system being down and no cors all look the same from here, the console has the rest
            console.error(error);

            show_status(message.status, "failed, webhook unreachable or no cors", true);
        }
    }

    posting = false;
}


//*****THREAD*****
//the users message on the right, pics show inline and other files by name, hands back its status line
function add_user_entry(text, files){
    const entry = make_element("div", "entry entry-user", "");

    const bubble = make_element("div", "bubble", "");

    if(text !== ""){
        bubble.appendChild(make_element("p", "", text));
    }

    for(let i = 0; i < files.length; i++){
        if(files[i].type.startsWith("image/")){
            const picture = make_element("img", "", "");

            //a blob url just for showing it here, the POST request reads the file itself
            picture.src = URL.createObjectURL(files[i]);

            picture.alt = files[i].name;

            bubble.appendChild(picture);
        }
        else{
            bubble.appendChild(make_element("p", "file-name", files[i].name));
        }
    }

    const status = make_element("p", "status", "waiting");

    entry.appendChild(bubble);

    entry.appendChild(status);

    thread.appendChild(entry);

    //keeps the newest entry in view, same as a real phone
    thread.scrollTop = thread.scrollHeight;

    return status;
}


//*****REPLIES*****
//header light, solid once the stream is open, the quick reconnect every 140s stays quiet, only a dead stream shows offline
export function show_stream_state(event){
    if(event.type === "open"){
        stream_status.textContent = "Live";

        stream_status.classList.add("is-live");
    }
    else if(event.target.readyState === EventSource.CLOSED){
        stream_status.textContent = "Offline";

        stream_status.classList.remove("is-live");
    }
}

//saves the user messages logged so far on the reply, the last one is the message it answered
async function save_user_messages(system_response){
    try{
        const response = await fetch("/api/user_messages?id=" + CONVERSATION_ID);

        if(response.ok){
            const logged = await response.json();

            system_response.user_messages = logged.user_messages;
        }
    }
    catch(error){
        console.error(error);
    }
}

//lists every field of the info under an entry, key on the left and value on the right
function add_info(entry, info){
    const info_rows = make_element("div", "info-rows", "");

    const keys = Object.keys(info);

    for(let i = 0; i < keys.length; i++){
        const value = info[keys[i]];

        //text shows as is, codes in one line, anything else as json
        let value_text = "";

        if(typeof value === "string"){
            //the enforcer reason comes with its line breaks written out as \n
            value_text = value.replaceAll("\\n", "\n");
        }
        else if(Array.isArray(value)){
            value_text = value.join(", ");
        }
        else{
            value_text = JSON.stringify(value);
        }

        if(value_text === ""){
            value_text = "none";
        }

        info_rows.appendChild(make_element("span", "info-key", keys[i]));

        info_rows.appendChild(make_element("pre", "info-value", value_text));
    }

    //folds away with a click, starts open since the info is the point
    const info_box = make_element("details", "info", "");

    info_box.open = true;

    info_box.appendChild(make_element("summary", "", "Info"));

    info_box.appendChild(info_rows);

    entry.appendChild(info_box);
}

//info lands right after its reply, so it goes under the last one, no match means nothing got sent, like checker_restricted
function show_info(info){
    let entry = null;

    if(system_responses.length > 0){
        const last_response = system_responses[system_responses.length - 1];

        if(last_response.info === null && last_response.text === info.reply_sent){
            last_response.info = info;

            entry = last_response.entry;
        }
    }

    if(entry === null){
        entry = make_element("div", "entry entry-system", "");

        thread.appendChild(entry);
    }

    add_info(entry, info);

    thread.scrollTop = thread.scrollHeight;
}

//one packet from the system, either a reply that goes in a bubble on the left, or the info behind the last reply
export function show_reply(event){
    const packet = JSON.parse(event.data);

    if(packet.info !== undefined){
        show_info(packet.info);

        return;
    }


    //*****MESSAGE*****
    const entry = make_element("div", "entry entry-system", "");

    const has_message = typeof packet.message === "string" && packet.message !== "";

    if(has_message){
        const bubble = make_element("div", "bubble", "");

        bubble.appendChild(make_element("p", "", packet.message));

        entry.appendChild(bubble);

        //its spot in the list rides on the entry, create example reads it back on a click
        entry.dataset.index = String(system_responses.length);

        const system_response = {"text": packet.message, "user_messages": [], "entry": entry, "info": null};

        system_responses.push(system_response);

        save_user_messages(system_response);
    }
    else{
        //an empty reply still shows up, so its never missed
        add_info(entry, {"message": ""});
    }

    thread.appendChild(entry);

    thread.scrollTop = thread.scrollHeight;
}
