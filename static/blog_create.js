// learn how to append elements fucker

let tagsdiv = document.getElementById("tagsdiv");
//const tagsdivtext = tagsdiv.innerHTML;

let tags_array = []

const submitbutton = document.getElementById("submit");
const tagsubmit = document.getElementById("tagsubmit");

submitbutton.addEventListener("click", SubmitForm);
tagsubmit.addEventListener("click", SubmitTags);

function SubmitTags() {
    let tagsform = document.forms["tagsform"]["tagsinput"].value;
    tags_array.push(tagsform);
    let p = document.createElement("p");
    p.textContent = tagsform;
    tagsdiv.append(p);
    console.log(tags_array);
}

function SubmitForm() {
    let blogcreateform = document.getElementById("blog_create_form");
    let formdata = new FormData(blogcreateform);
    let data = {
        "title": formdata.get("title"),
        "content": formdata.get("content"),
        "tags": tags_array,
        "category": formdata.get("category")
    }
    fetch(`/blog/create`, {
        "method": "POST",
        "headers": {
            "content-type": "application/json",
        },
        "body": JSON.stringify(data)
    }).then(response => {
        console.log(data);
        console.log(response);
        if (response.redirected) {
            window.location = response.url
        }
    });
    /*let tagsform = document.forms["tagsform"]["tagsinput"].value;
    let p = document.createElement("p");
    p.textContent = tagsform;
    tagsdiv.append(p);*/
    //console.log(request.json());
};