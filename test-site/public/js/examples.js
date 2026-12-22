//*****IMPORTS*****
import * as messaging from "./messaging.js";


//*****PAGE PARTS*****
const thread = document.getElementById("thread");

const example_button = document.getElementById("example-button");

const example_box = document.getElementById("example-box");

const example_type = document.getElementById("example-type");

const route_fields = document.getElementById("route-fields");

const route_code = document.getElementById("route-code");

const route_reason = document.getElementById("route-reason");

const response_fields = document.getElementById("response-fields");

const example_reply = document.getElementById("example-reply");

const example_output = document.getElementById("example-output");

const example_text = document.getElementById("example-text");

const copy_button = document.getElementById("example-copy");


//*****STATE*****
//true from the icon click till a response gets picked
let picking = false;

//state of the picked response, already written out the way the examples have it
let state_text = "";


//*****PICKING*****
//the icon starts picking, a second click calls it off
export function toggle_picking(){
    if(picking){
        stop_picking();

        return;
    }

    if(messaging.system_responses.length === 0){
        messaging.show_note("no response to pick yet");

        return;
    }

    picking = true;

    thread.classList.add("is-picking");

    example_button.classList.add("is-active");

    example_button.setAttribute("aria-pressed", "true");

    messaging.show_note("click a response");
}

//back to a normal thread
export function stop_picking(){
    picking = false;

    thread.classList.remove("is-picking");

    example_button.classList.remove("is-active");

    example_button.setAttribute("aria-pressed", "false");

    messaging.show_note("");
}

//opens the box for the clicked response, any other click in the thread does nothing
export function pick_response(event){
    if(!picking){
        return;
    }

    const entry = event.target.closest(".entry-system");

    //clicked a user message, the gap, or a reply that had no message in it
    if(entry === null || entry.dataset.index === undefined){
        return;
    }

    const index = Number(entry.dataset.index);

    stop_picking();

    //no logged messages means no state, so no example
    if(messaging.system_responses[index].user_messages.length === 0){
        messaging.show_note("no state logged for that one");

        return;
    }

    state_text = write_state(index);

    //fresh box every time, the type stays on whatever was used last
    route_code.value = "";

    route_reason.value = "";

    example_reply.value = "";

    show_example();

    example_box.showModal();
}


//*****STATE TEXT*****
//one user message written out, media only shows up when there was some, same as the examples
function write_user_message(user_message){
    //the system leaves a space after every text
    const user_text = '"user_text": ' + JSON.stringify(user_message.user_text.trim());

    const media_names = Object.keys(user_message.user_media);

    if(media_names.length === 0){
        return "{" + user_text + "}";
    }

    let media_text = "";

    for(let i = 0; i < media_names.length; i++){
        const media_element = user_message.user_media[media_names[i]];

        if(i > 0){
            media_text += ", ";
        }

        media_text += '"' + media_names[i] + '": {"media_description": ' + JSON.stringify(media_element.media_description) + "}";
    }

    return '{"user_media": {' + media_text + "}, " + user_text + "}";
}

//the state behind one response, written by hand since JSON.stringify leaves out the spaces the examples have
function write_state(index){
    const user_messages = messaging.system_responses[index].user_messages;

    //the last logged message is the one it answered, everything before it is history
    const current = user_messages.length - 1;

    let history_text = "";

    for(let i = 0; i < current; i++){
        //*****USER MESSAGE*****
        let message_text = JSON.stringify(user_messages[i].user_text.trim());

        if(Object.keys(user_messages[i].user_media).length > 0){
            message_text = write_user_message(user_messages[i]);
        }

        if(history_text !== ""){
            history_text += ", ";
        }

        history_text += '"user_message_' + i + '": ' + message_text;


        //*****ITS RESPONSE*****
        //i + 1 messages logged when it came in means it answered message i, some branches never reply so there may be none
        for(let j = 0; j < index; j++){
            if(messaging.system_responses[j].user_messages.length === i + 1){
                history_text += ', "system_response_' + i + '": ' + JSON.stringify(messaging.system_responses[j].text);
            }
        }
    }

    return '{"current_user_message": ' + write_user_message(user_messages[current]) + ', "message_history": {' + history_text + "}}";
}


//*****EXAMPLE BOX*****
//shows the fields of the picked type, and the example under them once theyre all filled
export function show_example(){
    //*****FIELDS*****
    const is_route = example_type.value === "route";

    route_fields.hidden = !is_route;

    response_fields.hidden = is_route;


    //*****ANSWER LINES*****
    //4 spaces in front of every line, same as the example files
    let answer_lines = "";

    let is_filled = false;

    if(is_route){
        const reason = route_reason.value.trim();

        is_filled = route_code.value !== "" && reason !== "";

        answer_lines = "    Route = " + route_code.value + "\n    Why: " + reason;
    }
    else{
        const reply = example_reply.value.trim();

        is_filled = reply !== "";

        answer_lines = "    Reply = " + JSON.stringify(reply);
    }


    //*****SHOW IT*****
    example_text.textContent = "    Ex N:\n    State = " + state_text + "\n" + answer_lines;

    example_output.hidden = !is_filled;

    copy_button.textContent = "Copy";
}

//puts the example on the clipboard exactly as shown
export async function copy_example(){
    try{
        await navigator.clipboard.writeText(example_text.textContent);

        copy_button.textContent = "Copied";
    }
    catch(error){
        console.error(error);

        copy_button.textContent = "Copy failed, select the text";
    }
}

//the x in the corner, escape does the same by itself
export function close_box(){
    example_box.close();
}
