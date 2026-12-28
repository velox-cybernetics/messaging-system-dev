//*****IMPORTS*****
import * as messaging from "./messaging.js";


//*****PAGE PARTS*****
const example_box = document.getElementById("example-box");

const example_type = document.getElementById("example-type");

const route_fields = document.getElementById("route-fields");

const route_code = document.getElementById("route-code");

const route_reason = document.getElementById("route-reason");

const response_fields = document.getElementById("response-fields");

const example_reply = document.getElementById("example-reply");

const analyzer_fields = document.getElementById("analyzer-fields");

const enforcer_fields = document.getElementById("enforcer-fields");

const regen_fields = document.getElementById("regen-fields");

const regen_violated = document.getElementById("regen-violated");

const regen_fixed = document.getElementById("regen-fixed");

const regen_reason = document.getElementById("regen-reason");

const example_page = document.getElementById("example-page");

const c_s_fields = document.getElementById("c-s-fields");

const c_s_prompt = document.getElementById("c-s-prompt");

const example_output = document.getElementById("example-output");

const box_tabs = document.querySelectorAll("#box-tabs .tab");

const rule_type = document.getElementById("rule-type");

const rule_input = document.getElementById("rule-input");

const rule_output = document.getElementById("rule-output");

const rule_text = document.getElementById("rule-text");

const rule_copy = document.getElementById("rule-copy");


//*****CODES*****
//same codes as the analyzer instructions in the system, a new service there needs a line here
const ANALYZER_CODES = [
    {"code": "s_p_0", "name": "window tint"},
    {"code": "s_p_1", "name": "vinyl wrap"},
    {"code": "s_p_2", "name": "clear ppf"},
    {"code": "s_p_3", "name": "colored ppf"},
    {"code": "s_p_4", "name": "ceramic coating"},
    {"code": "c_s_0", "name": "commercial vehicle wrap"},
    {"code": "c_s_1", "name": "vinyl wrap removal"},
    {"code": "c_s_2", "name": "multi color vinyl wrap"},
    {"code": "c_s_3", "name": "multi color colored ppf"}
];

//first line of every enforcer rule in the system, word for word, thats how a flagged one gets spotted in the reason
const ENFORCER_RULES = [
    {"code": "s_p_0", "name": "Is the current reply REPEATING a question exactly?"},
    {"code": "d_0", "name": "Is the current reply REPEATING a question the business already asked?"},
    {"code": "d_1", "name": "Is the current reply GIVING a booking date, or trying to get them booked?"},
    {"code": "b_0", "name": "Is the current reply PROMISING a date or a time?"}
];


//*****STATE*****
//the chat a response is being picked from, null when nothing is being picked
let picking_chat = null;

//state of the picked response, already written out the way the examples have it
let state_text = "";

//the reply the enforcer read, so the one from before any regen
let first_reply = "";

//id of the chat and the branch that wrote the picked response, they say where a pushed example goes
let example_id = "";

let example_branch = "";


//*****CHECK ROWS*****
//one row per code with a checkbox and its reason, made once when the page loads
function add_check_rows(fields, codes){
    for(let i = 0; i < codes.length; i++){
        const row = messaging.make_element("div", "check-row", "");

        const label = messaging.make_element("label", "check-label", "");

        const checkbox = messaging.make_element("input", "", "");

        checkbox.type = "checkbox";

        const reason = messaging.make_element("input", "field", "");

        reason.type = "text";

        reason.placeholder = "Why its true";

        reason.setAttribute("aria-label", "Reason for " + codes[i].code);

        label.appendChild(checkbox);

        label.appendChild(messaging.make_element("span", "", codes[i].code + ", " + codes[i].name));

        label.appendChild(messaging.make_element("span", "check-picked", ""));

        row.appendChild(label);

        row.appendChild(reason);

        fields.appendChild(row);
    }
}

add_check_rows(analyzer_fields, ANALYZER_CODES);

add_check_rows(enforcer_fields, ENFORCER_RULES);

//unchecks every row and marks the ones the system went with
function clear_check_rows(fields, codes, picked_codes, picked_text){
    const rows = fields.querySelectorAll(".check-row");

    for(let i = 0; i < rows.length; i++){
        rows[i].querySelector("input[type=checkbox]").checked = false;

        rows[i].querySelector(".field").value = "";

        const picked = rows[i].querySelector(".check-picked");

        picked.textContent = "";

        if(picked_codes.includes(codes[i].code)){
            picked.textContent = picked_text;
        }
    }
}


//*****PICKING*****
//the icon on the messaging tab
export function pick_from_messaging(){
    toggle_picking(messaging.main_chat);
}

//starts picking in a chat, a second click on its icon calls it off
export function toggle_picking(chat){
    if(picking_chat !== null){
        stop_picking();

        return;
    }

    if(chat.system_responses.length === 0){
        messaging.show_note(chat, "no response to pick yet");

        return;
    }

    picking_chat = chat;

    chat.thread.classList.add("is-picking");

    chat.example_button.classList.add("is-active");

    chat.example_button.setAttribute("aria-pressed", "true");

    messaging.show_note(chat, "click a response");
}

//back to a normal thread, leaving a chat calls this too so its always the one on screen being picked from
export function stop_picking(){
    if(picking_chat === null){
        return;
    }

    picking_chat.thread.classList.remove("is-picking");

    picking_chat.example_button.classList.remove("is-active");

    picking_chat.example_button.setAttribute("aria-pressed", "false");

    messaging.show_note(picking_chat, "");

    picking_chat = null;
}

//opens the box for the clicked response, any other click in the thread does nothing
export function pick_response(event){
    if(picking_chat === null){
        return;
    }

    const entry = event.target.closest(".entry-system");

    //clicked a user message, the gap, or a reply that had no message in it
    if(entry === null || entry.dataset.index === undefined){
        return;
    }

    const index = Number(entry.dataset.index);

    const chat = picking_chat;

    stop_picking();

    //no logged messages means no state, so no example
    if(chat.system_responses[index].user_messages.length === 0){
        messaging.show_note(chat, "no state logged for that one");

        return;
    }

    state_text = write_state(chat.system_responses, index);


    //*****WHAT THE SYSTEM DID*****
    const info = chat.system_responses[index].info;

    first_reply = chat.system_responses[index].text;

    example_id = chat.id;

    example_branch = "";

    let analyzer_codes = [];

    const flagged_codes = [];

    let violated = "";

    //info can go missing, the example still works without it
    if(info !== null){
        first_reply = info.first_reply;

        example_branch = info.branch;

        analyzer_codes = info.analyzer_codes;

        for(let i = 0; i < ENFORCER_RULES.length; i++){
            const rule = ENFORCER_RULES[i];

            if(rule.code.startsWith(info.branch + "_") && info.enforcer_reason.includes(rule.name)){
                flagged_codes.push(rule.code);

                violated += rule.name + " ";
            }
        }
    }


    //*****WHICH C_S REPLY*****
    //only the first ask runs the analyzer, after that its got the pic or asks again, just a first guess so it can be changed
    const user_messages = chat.system_responses[index].user_messages;

    c_s_fields.hidden = example_branch !== "c_s";

    c_s_prompt.value = "ar";

    if(analyzer_codes.length > 0){
        c_s_prompt.value = "aa";
    }
    else if(Object.keys(user_messages[user_messages.length - 1].user_media).length > 0){
        c_s_prompt.value = "arh";
    }


    //*****FRESH BOX*****
    //the type stays on whatever was used last
    clear_check_rows(analyzer_fields, ANALYZER_CODES, analyzer_codes, "system picked");

    clear_check_rows(enforcer_fields, ENFORCER_RULES, flagged_codes, "system flagged");

    regen_violated.value = violated.trim();

    regen_fixed.value = "";

    regen_reason.value = "";

    route_code.value = "";

    route_reason.value = "";

    example_reply.value = "";

    rule_input.value = "";

    show_example();

    show_rule();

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
function write_state(system_responses, index){
    const user_messages = system_responses[index].user_messages;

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
            if(system_responses[j].user_messages.length === i + 1){
                history_text += ', "system_response_' + i + '": ' + JSON.stringify(system_responses[j].text);
            }
        }
    }

    return '{"current_user_message": ' + write_user_message(user_messages[current]) + ', "message_history": {' + history_text + "}}";
}


//*****EXAMPLE BOX*****
//adds one finished example with its own push button, the code on the button says where it goes
function add_example(title, code, answer_lines){
    const block = messaging.make_element("div", "example-block", "");

    const push_button = messaging.make_element("button", "button button-solid", "Push");

    push_button.type = "button";

    push_button.dataset.code = code;

    block.appendChild(messaging.make_element("p", "label", title));

    block.appendChild(messaging.make_element("pre", "example-text", "    Ex N:\n    State = " + state_text + "\n" + answer_lines));

    block.appendChild(push_button);

    example_output.appendChild(block);
}

//one example per checked row that has a reason, extra_line goes between the state and the True
function add_checked_examples(fields, codes, extra_line){
    const rows = fields.querySelectorAll(".check-row");

    for(let i = 0; i < rows.length; i++){
        const is_checked = rows[i].querySelector("input[type=checkbox]").checked;

        const reason_field = rows[i].querySelector(".field");

        const reason = reason_field.value.trim();

        reason_field.hidden = !is_checked;

        if(is_checked && reason !== ""){
            add_example(codes[i].code + ", " + codes[i].name, codes[i].code, extra_line + "    True\n    Why: " + reason);
        }
    }
}

//shows the fields of the picked type, and the examples under them once theyre filled
export function show_example(){
    //*****FIELDS*****
    const type = example_type.value;

    route_fields.hidden = type !== "route";

    analyzer_fields.hidden = type !== "analyzer";

    response_fields.hidden = type !== "response";

    enforcer_fields.hidden = type !== "enforcer";

    regen_fields.hidden = type !== "regen";


    //*****EXAMPLES*****
    //4 spaces in front of every line, same as the example files
    example_output.textContent = "";

    if(type === "route"){
        const reason = route_reason.value.trim();

        if(route_code.value !== "" && reason !== ""){
            add_example("Route", route_code.value, "    Route = " + route_code.value + "\n    Why: " + reason);
        }
    }
    else if(type === "analyzer"){
        add_checked_examples(analyzer_fields, ANALYZER_CODES, "");
    }
    else if(type === "response"){
        const reply = example_reply.value.trim();

        let code = example_branch;

        if(example_branch === "c_s"){
            code = "c_s_" + c_s_prompt.value;
        }

        if(reply !== ""){
            add_example("Response, " + code, code, "    Reply = " + JSON.stringify(reply));
        }
    }
    else if(type === "enforcer"){
        add_checked_examples(enforcer_fields, ENFORCER_RULES, "    RESPONSE_TO_ANALYZE = " + JSON.stringify(first_reply) + "\n");
    }
    else{
        const violated = regen_violated.value.trim();

        const fixed = regen_fixed.value.trim();

        const reason = regen_reason.value.trim();

        if(violated !== "" && fixed !== "" && reason !== ""){
            const flagged_lines = "    RESPONSE_THAT_WAS_FLAGGED = " + JSON.stringify(first_reply) + "\n    REASON_VIOLATED = " + JSON.stringify(violated);

            add_example("Regen, " + example_branch, example_branch, flagged_lines + "\n    Fixed = " + JSON.stringify(fixed) + "\n    Why: " + reason);
        }
    }

    example_output.hidden = example_output.children.length === 0;
}


//*****RULE*****
//shows the typed rule the way the prompt files have it, generator rules are numbered and the rest are bullets
export function show_rule(){
    //a rule is one line in the prompt files, so any enter turns into a space
    const rule = rule_input.value.trim().replaceAll("\n", " ");

    let rule_mark = "- ";

    if(rule_type.value === "generator"){
        rule_mark = "N. ";
    }

    rule_text.textContent = "    " + rule_mark + rule;

    rule_output.hidden = rule === "";

    rule_copy.textContent = "Copy";
}


//*****BOX BUTTONS*****
//shows the page of the clicked tab in the box and hides the other one
export function show_box_page(event){
    const clicked_tab = event.target.closest(".tab");

    //clicked the gap between the tabs
    if(clicked_tab === null){
        return;
    }

    for(let i = 0; i < box_tabs.length; i++){
        const is_picked = box_tabs[i] === clicked_tab;

        box_tabs[i].classList.toggle("is-active", is_picked);

        box_tabs[i].setAttribute("aria-selected", String(is_picked));

        document.getElementById(box_tabs[i].dataset.page).hidden = !is_picked;
    }
}

//pushes the example of the clicked button to github, right where the system reads it from
export async function push_example(event){
    const push_button = event.target.closest("button");

    //clicked the text, not a button
    if(push_button === null){
        return;
    }

    const example_text = push_button.previousElementSibling;

    const example_packet = {"id": example_id, "type": example_type.value, "code": push_button.dataset.code, "text": example_text.textContent};


    //*****LOADING*****
    //nothing on the page can be clicked till its done, so one example never goes out twice
    example_page.inert = true;

    push_button.textContent = "Pushing";

    push_button.classList.add("is-loading");


    //*****PUSH*****
    try{
        const response = await fetch("/api/push_example", {"method": "POST", "headers": {"Content-Type": "application/json"}, "body": JSON.stringify(example_packet)});

        if(response.ok){
            const pushed = await response.json();

            push_button.disabled = true;

            push_button.textContent = "Pushed, Ex " + pushed.number + " in " + pushed.file;

            //0 means the same example was there before
            if(pushed.number === 0){
                push_button.textContent = "Already in " + pushed.file;
            }
        }
        else if(response.status === 500){
            push_button.textContent = "Push failed 500, try again";
        }
        else{
            const failed = await response.json();

            push_button.textContent = "Push failed, " + failed.error;
        }
    }
    catch(error){
        console.error(error);

        push_button.textContent = "Push failed, site unreachable";
    }

    push_button.classList.remove("is-loading");

    example_page.inert = false;
}

//puts the rule of the clicked copy button on the clipboard exactly as shown
export async function copy_example(event){
    const copy_button = event.target.closest("button");

    //clicked the text, not a button
    if(copy_button === null){
        return;
    }

    const example_text = copy_button.previousElementSibling;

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
