const STORAGE_KEY = "momentum-todos";

const taskList = document.querySelector("#todo-list");
const taskForm = document.querySelector("#todo-form");
const newTaskInput = document.querySelector("#new-task");
const taskCount = document.querySelector("#task-count");
const todoFooter = document.querySelector("#todo-footer");
const completionSummary = document.querySelector("#completion-summary");
const clearCompletedButton = document.querySelector("#clear-completed");
const collapseTodoButton = document.querySelector("#collapse-todo");
const clock = document.querySelector("#clock");
const todayDate = document.querySelector("#today-date");
const dailyQuote = document.querySelector("#daily-quote");
const storageWarning = document.querySelector("#storage-warning");

const dailyMessages = [
	"Só é Impossível até acontecer"
];

let tasks = [];
let draggedTaskId = null;
let preservedTaskData = null;
const todoCollapsed = localStorage.getItem("momentum-todo-collapsed") === "true";

function showStorageWarning() {
	storageWarning.textContent = "Saved tasks could not be read. The original data will be copied to a local recovery key before you change the list.";
	storageWarning.hidden = false;
}

function setTodoCollapsed(collapsed) {
	document.querySelector(".todo-panel").classList.toggle("is-collapsed", collapsed);
	collapseTodoButton.setAttribute("aria-expanded", String(!collapsed));
	const label = collapsed ? "Expand to-do list" : "Minimize to-do list";
	collapseTodoButton.setAttribute("aria-label", label);
	collapseTodoButton.title = label;
	localStorage.setItem("momentum-todo-collapsed", String(collapsed));
}

function saveTasks() {
	if (globalThis.chrome?.storage?.local) {
		const values = { [STORAGE_KEY]: tasks };
		if (preservedTaskData !== null) {
			values[`${STORAGE_KEY}-recovery`] = preservedTaskData;
			preservedTaskData = null;
		}
		chrome.storage.local.set(values);
		storageWarning.hidden = true;
		return;
	}

	if (preservedTaskData !== null) {
		localStorage.setItem(`${STORAGE_KEY}-recovery`, preservedTaskData);
		preservedTaskData = null;
	}
	localStorage.setItem(STORAGE_KEY, JSON.stringify(tasks));
	storageWarning.hidden = true;
}

function loadTasks() {
	if (globalThis.chrome?.storage?.local) {
		chrome.storage.local.get(STORAGE_KEY, (result) => {
			const storedTasks = result[STORAGE_KEY];
			if (storedTasks === undefined || Array.isArray(storedTasks)) {
				tasks = storedTasks || [];
			} else {
				preservedTaskData = JSON.stringify(storedTasks);
				tasks = [];
				showStorageWarning();
			}
			renderTasks();
		});
		return;
	}

	const storedTasksJson = localStorage.getItem(STORAGE_KEY);
	try {
		const storedTasks = JSON.parse(storedTasksJson || "[]");
		if (Array.isArray(storedTasks)) {
			tasks = storedTasks;
		} else {
			preservedTaskData = storedTasksJson;
			tasks = [];
			showStorageWarning();
		}
	} catch {
		preservedTaskData = storedTasksJson;
		tasks = [];
		showStorageWarning();
	}
	renderTasks();
}

function updateClock() {
	const now = new Date();
	clock.dateTime = now.toISOString();
	clock.textContent = new Intl.DateTimeFormat(undefined, {
		hour: "numeric",
		minute: "2-digit",
		second: "2-digit"
	}).format(now);
	todayDate.textContent = new Intl.DateTimeFormat(undefined, {
		weekday: "long",
		month: "long",
		day: "numeric"
	}).format(now);

	const dayOfYear = Math.floor((Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) - Date.UTC(now.getFullYear(), 0, 0)) / 86400000);
	dailyQuote.textContent = dailyMessages[dayOfYear % dailyMessages.length];
}

function createIconButton(label, iconPath, className) {
	const button = document.createElement("button");
	button.type = "button";
	button.className = `icon-button ${className}`;
	button.setAttribute("aria-label", label);
	button.title = label;

	const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
	icon.setAttribute("viewBox", "0 0 24 24");
	icon.setAttribute("aria-hidden", "true");
	const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
	path.setAttribute("d", iconPath);
	icon.append(path);
	button.append(icon);
	return button;
}

function renderTasks() {
	taskList.replaceChildren();
	taskCount.textContent = String(tasks.filter((task) => !task.completed).length);
	const completedCount = tasks.filter((task) => task.completed).length;
	todoFooter.hidden = tasks.length === 0;
	completionSummary.textContent = `${completedCount} completed`;
	clearCompletedButton.hidden = completedCount === 0;

	for (const task of tasks) {
		const row = document.createElement("li");
		row.className = `todo-item${task.completed ? " is-complete" : ""}`;
		row.dataset.taskId = task.id;
		row.draggable = true;

		const checkbox = document.createElement("input");
		checkbox.className = "task-checkbox";
		checkbox.type = "checkbox";
		checkbox.checked = task.completed;
		checkbox.setAttribute("aria-label", `Mark ${task.text} ${task.completed ? "incomplete" : "complete"}`);
		checkbox.addEventListener("change", () => {
			task.completed = checkbox.checked;
			saveTasks();
			renderTasks();
		});

		const text = document.createElement("span");
		text.className = "task-text";
		text.textContent = task.text;

		const actions = document.createElement("div");
		actions.className = "task-actions";
		const editButton = createIconButton("Edit task", "M12 20h9M16.5 3.5a2.12 2.12 0 0 1 3 3L8 18l-4 1 1-4Z", "edit-button");
		editButton.addEventListener("click", () => beginEdit(row, task));
		const removeButton = createIconButton("Remove task", "M3 6h18M8 6V4h8v2m3 0-1 14H6L5 6m4 4v6m6-6v6", "remove-button");
		removeButton.addEventListener("click", () => {
			tasks = tasks.filter((item) => item.id !== task.id);
			saveTasks();
			renderTasks();
		});
		actions.append(editButton, removeButton);

		row.append(checkbox, text, actions);
		row.addEventListener("dragstart", (event) => {
			draggedTaskId = task.id;
			row.classList.add("is-dragging");
			event.dataTransfer.effectAllowed = "move";
			event.dataTransfer.setData("text/plain", task.id);
		});
		row.addEventListener("dragend", () => {
			draggedTaskId = null;
			row.classList.remove("is-dragging");
			taskList.querySelectorAll(".is-drop-target").forEach((item) => item.classList.remove("is-drop-target"));
		});
		row.addEventListener("dragover", (event) => {
			event.preventDefault();
			if (task.id !== draggedTaskId) row.classList.add("is-drop-target");
		});
		row.addEventListener("dragleave", () => row.classList.remove("is-drop-target"));
		row.addEventListener("drop", (event) => {
			event.preventDefault();
			const sourceId = event.dataTransfer.getData("text/plain") || draggedTaskId;
			const sourceIndex = tasks.findIndex((item) => item.id === sourceId);
			const targetIndex = tasks.findIndex((item) => item.id === task.id);
			if (sourceIndex === -1 || targetIndex === -1 || sourceIndex === targetIndex) return;
			const [movedTask] = tasks.splice(sourceIndex, 1);
			tasks.splice(targetIndex, 0, movedTask);
			saveTasks();
			renderTasks();
		});

		taskList.append(row);
	}
}

function beginEdit(row, task) {
	const text = row.querySelector(".task-text");
	const input = document.createElement("input");
	input.className = "edit-input";
	input.type = "text";
	input.value = task.text;
	input.maxLength = 160;
	input.setAttribute("aria-label", "Edit task");

	const actions = row.querySelector(".task-actions");
	const saveButton = createIconButton("Save task", "m5 12 4 4L19 6", "save-button");
	const cancelButton = createIconButton("Cancel editing", "m18 6-12 12M6 6l12 12", "cancel-button");
	const saveEdit = () => {
		const nextText = input.value.trim();
		if (nextText) {
			task.text = nextText;
			saveTasks();
			renderTasks();
		} else {
			input.focus();
		}
	};

	saveButton.addEventListener("click", saveEdit);
	cancelButton.addEventListener("click", renderTasks);
	input.addEventListener("keydown", (event) => {
		if (event.key === "Enter") saveEdit();
		if (event.key === "Escape") renderTasks();
	});
	text.replaceWith(input);
	actions.replaceChildren(saveButton, cancelButton);
	input.focus();
	input.select();
}

taskForm.addEventListener("submit", (event) => {
	event.preventDefault();
	const text = newTaskInput.value.trim();
	if (!text) return;
	tasks.push({ id: crypto.randomUUID(), text, completed: false });
	saveTasks();
	renderTasks();
	taskForm.reset();
	newTaskInput.focus();
});

clearCompletedButton.addEventListener("click", () => {
	tasks = tasks.filter((task) => !task.completed);
	saveTasks();
	renderTasks();
});

collapseTodoButton.addEventListener("click", () => {
	setTodoCollapsed(!document.querySelector(".todo-panel").classList.contains("is-collapsed"));
});

setTodoCollapsed(todoCollapsed);
loadTasks();
updateClock();
setInterval(updateClock, 1000);
