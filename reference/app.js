"use strict";
(() => {
  const courses = window.FIELDNOTE_COURSES;
  const $ = (id) => document.getElementById(id);
  const grid = $("course-grid"), search = $("course-search"), dialog = $("details");
  const filterButtons = [...document.querySelectorAll("[data-filter]")];
  const STORAGE = "fieldnote-selfpaced-catalogue-v1";
  const artwork = "../assets/art/";
  let filter = "All", activeCourse = null, origin = null, scrollBefore = 0, canPersist = true;

  const element = (tag, text, classes = "") => {
    const n = document.createElement(tag);
    if (text !== null && text !== undefined) n.textContent = text;
    if (classes) n.className = classes;
    return n;
  };
  function emptyState() {
    const empty = Object.create(null);
    for (const course of courses) empty[course.id] = course.chapters.map(() => false);
    return empty;
  }
  function readProgress() {
    const clean = emptyState();
    let source;
    try { source = JSON.parse(localStorage.getItem(STORAGE) || "{}"); }
    catch (err) {
      if (err instanceof SyntaxError) return clean;
      canPersist = false;
      return clean;
    }
    if (!source || typeof source !== "object" || Array.isArray(source)) return clean;
    for (const course of courses) {
      const values = source[course.id];
      if (Array.isArray(values)) clean[course.id] = course.chapters.map((_, i) => values[i] === true);
    }
    return clean;
  }
  let progress = readProgress();
  function saveProgress() {
    try { localStorage.setItem(STORAGE, JSON.stringify(progress)); canPersist = true; }
    catch (_) { canPersist = false; }
  }
  const completed = (course) => progress[course.id].filter(Boolean).length;

  function arrow() {
    const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    icon.setAttribute("viewBox", "0 0 24 24");icon.setAttribute("aria-hidden", "true");
    const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    path.setAttribute("d", "M4 12h15m-6-6 6 6-6 6");path.setAttribute("fill", "none");
    path.setAttribute("stroke", "currentColor");path.setAttribute("stroke-width", "1.7");path.setAttribute("stroke-linecap", "round");path.setAttribute("stroke-linejoin", "round");
    icon.append(path);return icon;
  }
  function setMeta(node, course, showChapters=false) {
    const dot = () => { const n = element("span","·","meta-dot");n.setAttribute("aria-hidden","true");return n; };
    node.replaceChildren(element("span",course.topic,"topic-tag"),dot(),element("span",course.duration));
    if (showChapters) node.append(dot(),element("span",course.chapters.length + " chapters"));
    else node.append(dot(),element("span",course.level));
  }
  function meter(node, value, maximum) {
    node.setAttribute("aria-valuenow",String(value));
    node.firstElementChild.style.width = (value / maximum * 100) + "%";
  }

  function makeCard(course) {
    const card = element("article",null,"course-card");card.dataset.course = course.id;
    const artBox = element("div",null,"course-art");
    const img = element("img");img.src = artwork + course.art;img.alt = course.alt;img.width=720;img.height=400;img.loading="lazy";
    artBox.append(img);
    const main = element("div",null,"card-main");
    const meta = element("p",null,"course-meta");setMeta(meta,course);
    const title = element("h3",course.title);
    const description = element("p",course.description,"course-description");
    const progressPanel = element("div",null,"card-progress");
    const row = element("div",null,"progress-row");
    const count = element("span","","progress-value");count.dataset.progressCount = course.id;
    row.append(element("span","Chapter progress"),count);
    const bar = element("div",null,"meter");
    bar.setAttribute("role","progressbar");bar.setAttribute("aria-label",course.title + " chapter progress");
    bar.setAttribute("aria-valuemin","0");bar.setAttribute("aria-valuemax","3");bar.append(element("span"));
    progressPanel.append(row,bar);
    const foot = element("div",null,"card-footer");
    const ordinal = String(courses.indexOf(course)+1).padStart(2,"0");
    const action = element("button",null,"open-course");action.type = "button";action.dataset.open = course.id;
    action.append(element("span",""),arrow());
    action.addEventListener("click",()=>openCourse(course,action));
    foot.append(element("span","COURSE " + ordinal,"course-number"),action);
    main.append(meta,title,description,progressPanel,foot);card.append(artBox,main);
    updateCard(card,course);
    return card;
  }
  function updateCard(card,course) {
    const n=completed(course);
    card.querySelector(".progress-value").textContent=n + " / 3 chapters";
    meter(card.querySelector(".meter"),n,3);
    const btn=card.querySelector(".open-course");
    const action=n===0?"Open course":n===3?"Review course":"Continue course";
    btn.firstElementChild.textContent=action;
    btn.setAttribute("aria-label",action + ": " + course.title);
  }
  function render() {
    const terms=search.value.normalize("NFKC").toLocaleLowerCase("en").trim().split(/\s+/).filter(Boolean);
    const shown=courses.filter((course) => (filter==="All"||course.topic===filter) &&
      terms.every((term)=>[course.title,course.topic].join(" ").normalize("NFKC").toLocaleLowerCase("en").includes(term)));
    $("result-count").textContent=shown.length+(shown.length===1?" course":" courses");
    filterButtons.forEach((b)=>b.setAttribute("aria-pressed",String(b.dataset.filter===filter)));
    if (!shown.length) {
      grid.replaceChildren($("empty-template").content.cloneNode(true));
      $("clear-filters").addEventListener("click",() => {
        filter="All";search.value="";render();search.focus({preventScroll:true});
      });
      return;
    }
    grid.replaceChildren(...shown.map(makeCard));
  }

  function makeChapter(chapter,course,i) {
    const row=element("li",null,"chapter");row.dataset.chapter=chapter.id;
    const top=element("div",null,"chapter-top");
    const heading=element("div");
    heading.append(element("p","CHAPTER "+String(i+1).padStart(2,"0")+" · "+chapter.minutes+" MIN","chapter-number"),element("h4",chapter.title));
    const label=element("label",null,"check-label");
    const box=element("input");box.type="checkbox";box.dataset.chapterToggle=chapter.id;
    box.setAttribute("aria-label","Complete chapter: "+chapter.title);
    box.checked=progress[course.id][i];
    const checkText=element("span",box.checked?"Completed":"Mark complete","check-text");
    label.append(box,checkText);
    box.addEventListener("change",()=>{
      progress[course.id][i]=box.checked;saveProgress();updateProgress();
    });
    top.append(heading,label);
    const note=element("p",chapter.note,"chapter-note");
    const exercise=element("p",null,"practice");
    exercise.append(element("strong","TRY IT"),document.createTextNode(chapter.practice));
    row.append(top,note,exercise);
    return row;
  }
  function openCourse(course,trigger) {
    if(dialog.open)return;
    activeCourse=course;origin=trigger;scrollBefore=window.scrollY;
    $("detail-art").src=artwork+course.art;$("detail-art").alt=course.alt;
    setMeta($("detail-meta"),course,true);$("detail-title").textContent=course.title;
    $("detail-description").textContent=course.description;
    $("chapters").replaceChildren(...course.chapters.map((c,i)=>makeChapter(c,course,i)));
    $("detail-meter").setAttribute("aria-label",course.title+" chapter progress");
    updateProgress();
    dialog.showModal();document.body.classList.add("reading");
    dialog.scrollTop=0;$("close-details").focus({preventScroll:true});
  }
  function updateProgress() {
    let total=0,finished=0;
    for(const course of courses){
      const n=completed(course);total+=n;if(n===3)finished+=1;
      const card=grid.querySelector('[data-course="'+course.id+'"]');
      if(card)updateCard(card,course);
    }
    $("overall-meter").setAttribute("aria-valuenow",String(total));
    $("overall-meter").style.setProperty("--rate",String(Math.round(total/18*100)));
    $("overall-percent").textContent=Math.round(total/18*100)+"%";
    $("overall-count").textContent=total+" of 18 chapters complete";
    $("course-count").textContent=finished+" of 6 courses finished";
    $("reset-progress").disabled=total===0;
    $("storage-status").textContent=canPersist?"Saved on this device":"Progress in this session";
    if(activeCourse){
      const n=completed(activeCourse);
      $("detail-count").textContent=n+" of 3 chapters complete";
      meter($("detail-meter"),n,3);
      activeCourse.chapters.forEach((chapter,i)=>{
        const input=$("chapters").querySelector('[data-chapter-toggle="'+chapter.id+'"]');
        if(input) {
          input.checked=progress[activeCourse.id][i];
          input.nextElementSibling.textContent=input.checked?"Completed":"Mark complete";
        }
      });
    }
  }
  filterButtons.forEach((button)=>button.addEventListener("click",()=>{filter=button.dataset.filter;render()}));
  search.addEventListener("input",render);
  $("reset-progress").addEventListener("click",()=>{
    progress=emptyState();saveProgress();updateProgress();
    $("progress-heading").setAttribute("tabindex","-1");
    $("progress-heading").focus({preventScroll:true});
  });
  $("close-details").addEventListener("click",()=>dialog.close());
  dialog.addEventListener("close",()=>{
    document.body.classList.remove("reading");activeCourse=null;
    if(origin&&origin.isConnected)origin.focus({preventScroll:true});
    else search.focus({preventScroll:true});
    if(Math.abs(window.scrollY-scrollBefore)>1)window.scrollTo(0,scrollBefore);
    origin=null;
  });
  render();updateProgress();
})();
