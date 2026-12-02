import flet as ft
import tkinter as tk
import json

# get screen size and calculate starting window size
def get_screen_size():
    root = tk.Tk()
    width = root.winfo_screenwidth() * .3
    height = root.winfo_screenheight() * .8
    root.destroy()
    return (width, height)

# close task creation menu
def close_creation_menu(page, task):
    if task in page.overlay:
        page.overlay.remove(task)
    page.update()

# date picker
def date_selector(date, button, task):
    def date_change(e: ft.Event[ft.DatePicker]):
        task[1] = e.control.value
        button.content.value = task[1].strftime("%B %d %Y")

    return ft.DatePicker(
        first_date=date,
        current_date=date,
        on_change=date_change
    )

# time picker
def time_selector(time, button, task):
    def time_change(e: ft.Event[ft.TimePicker]):
        task[2] = e.control.value
        button.content.value = task[2].strftime("%I:%M %p")

    return ft.TimePicker(
        value=time,
        entry_mode=ft.TimePickerEntryMode.DIAL,
        on_change=time_change
    )

# toggles day buttons
def day_selection(e):
    button = e.control
    button.data = not button.data
    button.bgcolor = ft.Colors.BLUE if button.data else ft.Colors.BLACK

# create a button for each day of the week
def create_day_buttons(day, selected):
    return ft.Button(
        width=35,
        content=day,
        style=ft.ButtonStyle(
            shape=ft.CircleBorder(),
            padding=0,
            visual_density=ft.VisualDensity.COMPACT
        ),
        data=selected,
        bgcolor=ft.Colors.BLUE if selected else ft.Colors.BLACK,
        on_click=day_selection
    )

# list for weekdays
weekdays = ["S", "M", "T", "W", "T", "F", "S"]

# create buttons for each day of the week
def week_day_buttons(week):
    return [create_day_buttons(day, selected) for day, selected in zip(weekdays, week)]

# reads all tasks from Flet SharedPreferences
async def load_all_tasks(prefs):
    raw = await prefs.get("tasks")
    if not raw:
        return []
    if isinstance(raw, str):
        try:
            data = json.loads(raw)
            return data if isinstance(data, list) else []
        except json.JSONDecodeError:
            return []
    return raw if isinstance(raw, list) else []

# saves user inputted data to Flet storage
async def save_task(prefs, task, name, repeated, week_row):
    new_task = [
        name,
        task[1],
        task[2],
        repeated,
        [button.data for button in week_row.controls]
    ]
    str_task = [str(item) for item in new_task]
    all_tasks = await load_all_tasks(prefs)
    all_tasks.append(str_task)
    await prefs.set("tasks", json.dumps(all_tasks))

# updates an existing task in Flet storage by index
async def update_task(prefs, task_index, task, name, repeated, week_row):
    updated_task = [
        name,
        task[1],
        task[2],
        repeated,
        [button.data for button in week_row.controls]
    ]
    str_task = [str(item) for item in updated_task]
    all_tasks = await load_all_tasks(prefs)
    if 0 <= task_index < len(all_tasks):
        all_tasks[task_index] = str_task
        await prefs.set("tasks", json.dumps(all_tasks))

# deletes a task from Flet storage by index
async def delete_task(prefs, task_index):
    all_tasks = await load_all_tasks(prefs)
    if 0 <= task_index < len(all_tasks):
        all_tasks.pop(task_index)
        await prefs.set("tasks", json.dumps(all_tasks))