// static/script.js
// Shared page scripts. Each block checks whether its elements exist on the current page,
// so one page's script never breaks another page.


/* --- Add platform button --- */
{
    const addPlatformBtn = document.getElementById('addPlatformBtn');
    if (addPlatformBtn) {
        addPlatformBtn.addEventListener('click', function () {
            console.log("Hier würde JavaScript per DOM-Manipulation ein weiteres URL-Input-Feld einfügen.");
        });
    }
}


/* --- Profile picture preview --- */
{
    const fileInput = document.getElementById('profilePicture');
    const imagePreview = document.getElementById('imagePreview');

    if (fileInput && imagePreview) { // only if both elements exist on the current page
        fileInput.addEventListener('change', function (event) {
            const file = event.target.files[0];
            if (file) {
                const imageUrl = URL.createObjectURL(file);
                imagePreview.src = imageUrl;
                imagePreview.style.display = 'block';
                imagePreview.onload = () => URL.revokeObjectURL(imagePreview.src);
            } else {
                imagePreview.src = '';
                imagePreview.style.display = 'none';
            }
        });
    }
}


/* --- Genre picker (create event) ---
   Searchable dropdown, selected genres become tags with a hidden "genres" field.
   Already selected genres are hidden from the list. In Flask: request.form.getlist("genres") */
function initGenrePicker() {
    const picker = document.getElementById("genre-picker");
    if (!picker) return; // page has no genre picker
    const search = document.getElementById("genre-search");
    const list = document.getElementById("genre-options");
    const tags = document.getElementById("genre-tags");
    const empty = document.getElementById("genre-empty");
    const options = [...list.querySelectorAll(".suggest-option")];
    let activeIndex = -1;

    const visibleOptions = () => options.filter(option => !option.hidden);

    function setActive(index) {
        const visible = visibleOptions();
        options.forEach(option => option.classList.remove("is-active"));
        activeIndex = visible.length ? Math.max(0, Math.min(index, visible.length - 1)) : -1;
        if (activeIndex < 0) {
            search.removeAttribute("aria-activedescendant");
            return;
        }
        const active = visible[activeIndex];
        active.classList.add("is-active");
        search.setAttribute("aria-activedescendant", active.id);
        active.scrollIntoView({ block: "nearest" });
    }

    function filterOptions() {
        const query = search.value.trim().toLowerCase();
        options.forEach(option => {
            const isSelected = option.dataset.selected === "true";
            option.hidden = isSelected || !option.textContent.toLowerCase().includes(query);
        });
        empty.hidden = visibleOptions().length > 0;
        setActive(0);
    }

    function openList() {
        filterOptions();
        list.hidden = false;
        search.setAttribute("aria-expanded", "true");
    }

    function closeList() {
        list.hidden = true;
        search.setAttribute("aria-expanded", "false");
        search.removeAttribute("aria-activedescendant");
    }

    function selectOption(option, focusSearch = true) {
        option.dataset.selected = "true";

        const tag = document.createElement("span");
        tag.className = "tag";
        tag.textContent = option.textContent;

        const hidden = document.createElement("input");
        hidden.type = "hidden";
        hidden.name = "genres";
        hidden.value = option.dataset.value;

        const remove = document.createElement("button");
        remove.type = "button";
        remove.textContent = "✕";
        remove.setAttribute("aria-label", option.textContent + " entfernen");
        remove.addEventListener("click", () => {
            option.dataset.selected = "false";
            tag.remove();
            if (!list.hidden) filterOptions();
            search.focus();
        });

        tag.append(hidden, remove);
        tags.append(tag);

        search.value = "";
        filterOptions();
        if (focusSearch) search.focus();
    }

    search.addEventListener("focus", openList);
    search.addEventListener("input", openList);
    search.addEventListener("blur", closeList);

    search.addEventListener("keydown", event => {
        const visible = visibleOptions();
        if (event.key === "ArrowDown") {
            event.preventDefault();
            list.hidden ? openList() : setActive(activeIndex + 1);
        } else if (event.key === "ArrowUp") {
            event.preventDefault();
            setActive(activeIndex - 1);
        } else if (event.key === "Enter") {
            // Never submit the form from the genre field
            event.preventDefault();
            if (!list.hidden && visible[activeIndex]) selectOption(visible[activeIndex]);
        } else if (event.key === "Escape") {
            closeList();
        } else if (event.key === "Backspace" && search.value === "") {
            // Empty field: Backspace removes the last tag
            const lastRemove = tags.querySelector(".tag:last-child button");
            if (lastRemove) lastRemove.click();
        }
    });

    // Keep focus in the search field while clicking an option
    list.addEventListener("mousedown", event => event.preventDefault());
    list.addEventListener("click", event => {
        const option = event.target.closest(".suggest-option");
        if (option) selectOption(option);
    });
    list.addEventListener("mousemove", event => {
        const option = event.target.closest(".suggest-option");
        if (option) setActive(visibleOptions().indexOf(option));
    });

    // Clicking anywhere in the box focuses the search field
    picker.addEventListener("click", event => {
        if (!event.target.closest("button, .suggest-list")) search.focus();
    });

    // Restore the genres from the last submit after a validation error
    options.filter(option => option.dataset.preselected === "true")
        .forEach(option => selectOption(option, false));
}

initGenrePicker();


/* --- Address picker (create event) ---
   Suggests real addresses while typing, using the free Photon API (OpenStreetMap data).
   The selected address is split into hidden fields that match table ADDRESS:
   request.form["address-street"], ["address-building-no"], ["address-zip"], ["address-city"], ["address-country"] */
function initAddressPicker() {
    const picker = document.getElementById("address-picker");
    if (!picker) return; // page has no address picker
    const input = document.getElementById("event-location");
    const list = document.getElementById("address-options");
    const fields = {
        street: document.getElementById("address-street"),
        buildingNo: document.getElementById("address-building-no"),
        zip: document.getElementById("address-zip"),
        city: document.getElementById("address-city"),
        country: document.getElementById("address-country"),
    };

    // Germany only, results in German. Streets are suggested too, so results appear before the house number is typed.
    const API_URL = "https://photon.komoot.io/api/";
    const BBOX_GERMANY = "5.87,47.27,15.04,55.06";
    const MIN_CHARS = 3;
    const DEBOUNCE_MS = 300;

    let results = [];
    let activeIndex = -1;
    let debounceTimer = null;
    let controller = null;
    let chosenStreet = null; // street picked without house number, keeps its town for the next search

    function clearFields() {
        Object.values(fields).forEach(field => field.value = "");
    }

    // Photon returns the place under different keys depending on its size
    const placeOf = p => p.city || p.town || p.village || p.locality || p.district || p.county || "";
    const isHouse = p => Boolean(p.housenumber);

    function formatAddress(p) {
        const streetLine = [p.street, p.housenumber].filter(Boolean).join(" ");
        const cityLine = [p.postcode, placeOf(p)].filter(Boolean).join(" ");
        return [streetLine, cityLine].filter(Boolean).join(", ");
    }

    function openList() {
        list.hidden = false;
        input.setAttribute("aria-expanded", "true");
    }

    function closeList() {
        list.hidden = true;
        input.setAttribute("aria-expanded", "false");
        input.removeAttribute("aria-activedescendant");
    }

    function showMessage(text) {
        results = [];
        activeIndex = -1;
        list.innerHTML = "";
        const item = document.createElement("li");
        item.className = "suggest-empty";
        item.textContent = text;
        list.append(item);
        openList();
    }

    function setActive(index) {
        const items = [...list.querySelectorAll(".suggest-option")];
        items.forEach(item => item.classList.remove("is-active"));
        activeIndex = items.length ? Math.max(0, Math.min(index, items.length - 1)) : -1;
        if (activeIndex < 0) return;
        items[activeIndex].classList.add("is-active");
        input.setAttribute("aria-activedescendant", items[activeIndex].id);
        items[activeIndex].scrollIntoView({ block: "nearest" });
    }

    function renderResults() {
        list.innerHTML = "";
        if (!results.length) {
            showMessage("Keine passende Adresse gefunden");
            return;
        }
        results.forEach((p, index) => {
            const item = document.createElement("li");
            item.className = "suggest-option";
            item.id = "address-option-" + index;
            item.setAttribute("role", "option");
            item.dataset.index = index;
            item.textContent = isHouse(p) ? p.street + " " + p.housenumber : p.street + " …";
            const detail = document.createElement("small");
            const place = [[p.postcode, placeOf(p)].filter(Boolean).join(" "), p.country].filter(Boolean).join(", ");
            detail.textContent = isHouse(p) ? place : place + " · Hausnummer ergänzen";
            item.append(detail);
            list.append(item);
        });
        const footer = document.createElement("li");
        footer.className = "suggest-footer";
        footer.textContent = "Adressdaten © OpenStreetMap";
        list.append(footer);
        openList();
        setActive(0);
    }

    async function search(query) {
        if (controller) controller.abort(); // cancel the previous, outdated request
        controller = new AbortController();
        // After picking a street, search within its town (otherwise "Hauptstraße 5" matches all of Germany)
        const fullQuery = chosenStreet && query.startsWith(chosenStreet.street) ? query + ", " + chosenStreet.place : query;
        const params = new URLSearchParams({ q: fullQuery, lang: "de", limit: 8, bbox: BBOX_GERMANY });
        params.append("layer", "house");
        params.append("layer", "street");
        try {
            const response = await fetch(API_URL + "?" + params, { signal: controller.signal });
            if (!response.ok) throw new Error(response.status);
            const data = await response.json();
            const seen = new Set();
            results = data.features
                .map(feature => feature.properties)
                // Streets come back with the street name in "name"
                .map(p => (p.street ? p : { ...p, street: p.name }))
                .filter(p => p.street && placeOf(p))
                .filter(p => !isHouse(p) || p.postcode) // ZIP is required in table ADDRESS
                .filter(p => {
                    // Long streets are split into several OSM parts – show each street only once
                    const key = [p.street, p.housenumber, p.postcode, placeOf(p)].join("|");
                    if (seen.has(key)) return false;
                    seen.add(key);
                    return true;
                })
                .slice(0, 6);
            renderResults();
        } catch (error) {
            if (error.name === "AbortError") return;
            showMessage("Adresssuche gerade nicht erreichbar");
        }
    }

    function selectResult(index) {
        const p = results[index];
        if (!p) return;

        // Street without house number: take the street and let the user type the number
        if (!isHouse(p)) {
            chosenStreet = { street: p.street, place: [p.postcode, placeOf(p)].filter(Boolean).join(" ") };
            input.value = p.street + " ";
            input.focus();
            input.dispatchEvent(new Event("input"));
            return;
        }

        input.value = formatAddress(p);
        fields.street.value = p.street;
        fields.buildingNo.value = p.housenumber;
        fields.zip.value = p.postcode;
        fields.city.value = placeOf(p);
        fields.country.value = p.country || "Deutschland";
        input.setCustomValidity("");
        closeList();
    }

    input.addEventListener("input", () => {
        clearFields(); // typed text no longer matches a selected address
        if (chosenStreet && !input.value.startsWith(chosenStreet.street)) chosenStreet = null;
        clearTimeout(debounceTimer);
        const query = input.value.trim();
        if (query.length < MIN_CHARS) {
            closeList();
            return;
        }
        showMessage("Suche …");
        debounceTimer = setTimeout(() => search(query), DEBOUNCE_MS);
    });

    input.addEventListener("keydown", event => {
        if (event.key === "ArrowDown") {
            event.preventDefault();
            setActive(activeIndex + 1);
        } else if (event.key === "ArrowUp") {
            event.preventDefault();
            setActive(activeIndex - 1);
        } else if (event.key === "Enter" && !list.hidden) {
            event.preventDefault();
            selectResult(activeIndex);
        } else if (event.key === "Escape") {
            closeList();
        }
    });

    input.addEventListener("blur", closeList);

    // Keep focus in the input while clicking a suggestion
    list.addEventListener("mousedown", event => event.preventDefault());
    list.addEventListener("click", event => {
        const option = event.target.closest(".suggest-option");
        if (option) selectResult(Number(option.dataset.index));
    });

    // Text typed but no address chosen: block saving with a message
    input.form.addEventListener("submit", event => {
        if (input.value.trim() && !fields.street.value) {
            event.preventDefault();
            input.setCustomValidity("Bitte wähle eine Adresse aus der Liste aus.");
            input.reportValidity();
        }
    });
    input.addEventListener("input", () => input.setCustomValidity(""));
}

initAddressPicker();


/* --- Event dates (create event) ---
   Single-day event: end date = start date; if the end time is before the start time, the event ends the next day.
   Multi-day event: the end date field is shown and sent as "event-end-date". */
function initEventDates() {
    const multiDay = document.getElementById("event-multi-day");
    if (!multiDay) return; // page has no event dates
    const dateRow = document.getElementById("date-row");
    const endDateField = document.getElementById("end-date-field");
    const startDate = document.getElementById("event-date");
    const endDate = document.getElementById("event-end-date");
    const startTime = document.getElementById("event-start");
    const endTime = document.getElementById("event-end");
    const endHint = document.getElementById("end-hint");

    const toDate = (date, time) => new Date(date + "T" + time);
    const formatDay = date => date.toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit", year: "numeric" });

    function nextDay(dateValue) {
        const date = new Date(dateValue + "T00:00");
        date.setDate(date.getDate() + 1);
        return date;
    }

    function update() {
        const isMultiDay = multiDay.checked;

        endDateField.hidden = !isMultiDay;
        endDate.disabled = !isMultiDay; // disabled fields are not sent
        endDate.required = isMultiDay;
        dateRow.classList.toggle("is-single-day", !isMultiDay);
        endDate.min = startDate.value;

        // Suggest the next day when switching to multi-day
        if (isMultiDay && startDate.value && (!endDate.value || endDate.value < startDate.value)) {
            const date = nextDay(startDate.value);
            endDate.value = [date.getFullYear(), String(date.getMonth() + 1).padStart(2, "0"), String(date.getDate()).padStart(2, "0")].join("-");
        }

        endHint.hidden = true;
        endTime.setCustomValidity("");
        if (!startDate.value || !startTime.value || !endTime.value) return;

        if (!isMultiDay && endTime.value <= startTime.value) {
            // e.g. 22:00 – 03:00
            endHint.textContent = "Endet am Folgetag (" + formatDay(nextDay(startDate.value)) + ")";
            endHint.hidden = false;
        }

        if (isMultiDay && endDate.value && toDate(endDate.value, endTime.value) <= toDate(startDate.value, startTime.value)) {
            endTime.setCustomValidity("Das Ende muss nach dem Beginn liegen.");
        }
    }

    [multiDay, startDate, endDate, startTime, endTime].forEach(field => {
        field.addEventListener("input", update);
        field.addEventListener("change", update);
    });
    update();
}

initEventDates();


/* --- Filter picker (explore events) ---
   Searchable single-select dropdown in the style of the genre picker.
   Markup: .filter-picker[data-filter-picker] with a hidden input (name = filter),
   a text input (combobox) and a .suggest-list. Selecting an option submits the form. */
function initFilterPicker(picker) {
    const hidden = picker.querySelector('input[type="hidden"]');
    const search = picker.querySelector(".filter-picker-input");
    const list = picker.querySelector(".suggest-list");
    const empty = list.querySelector(".suggest-empty");
    const options = [...list.querySelectorAll(".suggest-option")];
    const defaultPlaceholder = search.placeholder; // e.g. "Alle Genres"
    let activeIndex = -1;

    // Label of the currently selected option ("" for "Alle ...")
    const selectedOption = () => options.find(option => option.dataset.value === hidden.value);
    const selectedLabel = () => {
        const option = selectedOption();
        return option && option.dataset.value !== "" ? option.textContent.trim() : "";
    };

    const visibleOptions = () => options.filter(option => !option.hidden);

    function setActive(index) {
        const visible = visibleOptions();
        options.forEach(option => option.classList.remove("is-active"));
        activeIndex = visible.length ? Math.max(0, Math.min(index, visible.length - 1)) : -1;
        if (activeIndex < 0) {
            search.removeAttribute("aria-activedescendant");
            return;
        }
        const active = visible[activeIndex];
        active.classList.add("is-active");
        search.setAttribute("aria-activedescendant", active.id);
        active.scrollIntoView({ block: "nearest" });
    }

    function filterOptions(query) {
        const text = query.trim().toLowerCase();
        options.forEach(option => {
            option.hidden = !option.textContent.toLowerCase().includes(text);
        });
        empty.hidden = visibleOptions().length > 0;
    }

    function openList() {
        // Empty field while open, so typing searches right away
        search.placeholder = selectedLabel() || defaultPlaceholder;
        search.value = "";
        filterOptions("");
        list.hidden = false;
        search.setAttribute("aria-expanded", "true");
        setActive(Math.max(0, visibleOptions().indexOf(selectedOption())));
    }

    function closeList() {
        list.hidden = true;
        search.setAttribute("aria-expanded", "false");
        search.removeAttribute("aria-activedescendant");
        search.placeholder = defaultPlaceholder;
        search.value = selectedLabel(); // restore the current selection
    }

    function selectOption(option) {
        const changed = hidden.value !== option.dataset.value;
        hidden.value = option.dataset.value;
        closeList();
        search.blur();
        if (changed) hidden.form.submit();
    }

    search.addEventListener("focus", openList);
    search.addEventListener("click", () => { if (list.hidden) openList(); });
    search.addEventListener("input", () => {
        filterOptions(search.value);
        setActive(0);
    });
    search.addEventListener("blur", closeList);

    search.addEventListener("keydown", event => {
        const visible = visibleOptions();
        if (event.key === "ArrowDown") {
            event.preventDefault();
            list.hidden ? openList() : setActive(activeIndex + 1);
        } else if (event.key === "ArrowUp") {
            event.preventDefault();
            setActive(activeIndex - 1);
        } else if (event.key === "Enter") {
            // Choose the active option instead of submitting the raw text
            event.preventDefault();
            if (!list.hidden && visible[activeIndex]) selectOption(visible[activeIndex]);
        } else if (event.key === "Escape") {
            closeList();
            search.blur();
        }
    });

    // Keep focus in the field while clicking an option
    list.addEventListener("mousedown", event => event.preventDefault());
    list.addEventListener("click", event => {
        const option = event.target.closest(".suggest-option");
        if (option) selectOption(option);
    });
    list.addEventListener("mousemove", event => {
        const option = event.target.closest(".suggest-option");
        if (option) setActive(visibleOptions().indexOf(option));
    });
}

document.querySelectorAll("[data-filter-picker]").forEach(initFilterPicker);