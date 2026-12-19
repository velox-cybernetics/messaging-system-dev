//*****IMPORTS*****
import * as messaging from "./messaging.js";
import * as settings from "./settings.js";


//*****PAGE PARTS*****
const tab_buttons = document.querySelectorAll(".tab");

const panels = document.querySelectorAll(".panel");


//*****TABS*****
//shows the page of the clicked tab and hides the other one
function show_tab(event){
    const picked = event.currentTarget.dataset.tab;

    for(let i = 0; i < tab_buttons.length; i++){
        const is_picked = tab_buttons[i].dataset.tab === picked;

        tab_buttons[i].classList.toggle("is-active", is_picked);

        tab_buttons[i].setAttribute("aria-selected", String(is_picked));
    }

    for(let i = 0; i < panels.length; i++){
        panels[i].hidden = panels[i].id !== picked + "-panel";
    }
}


//*****START*****
//this pages conversation id goes up top so it can be found in the system logs
document.getElementById("conversation-id").textContent = messaging.CONVERSATION_ID;

//saved webhook url back in its box, plus the sites own reply webhook
settings.load_settings();


//*****BUTTONS*****
for(let i = 0; i < tab_buttons.length; i++){
    tab_buttons[i].addEventListener("click", show_tab);
}

document.getElementById("attach-button").addEventListener("click", messaging.open_file_picker);

document.getElementById("file-input").addEventListener("change", messaging.add_files);

document.getElementById("tray").addEventListener("click", messaging.remove_file);

document.getElementById("compose-text").addEventListener("keydown", messaging.send_on_enter);

document.getElementById("compose-form").addEventListener("submit", messaging.send_message);

document.getElementById("settings-form").addEventListener("submit", settings.save_settings);


//*****REPLY STREAM*****
//system replies come down this line, the browser reconnects by itself whenever it drops
const reply_stream = new EventSource("/api/stream?id=" + messaging.CONVERSATION_ID);

reply_stream.addEventListener("open", messaging.show_stream_state);

reply_stream.addEventListener("error", messaging.show_stream_state);

reply_stream.addEventListener("message", messaging.show_reply);
