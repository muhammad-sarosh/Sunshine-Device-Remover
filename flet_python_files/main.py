import flet as ft
import string
import random
import os
import sys
import json

from components import DeviceEntry
from constants import colors, sizes, border_radius

def main(page: ft.Page):
    def set_info_text(text):
        nonlocal device_entries_listview, info_text, spacer, info_text_container, page

        info_text.value = text
        info_text_container.visible = True
        spacer.visible = True
        device_entries_listview.visible = False
        page.update()

    def delete_from_file(entry_to_delete):
        nonlocal DATA_FILE, page

        try:
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
        except Exception as e:
            set_info_text(f"The data file could not be loaded: {e}")
            return
        
        if "sunshine_file_path" not in data:
            set_info_text("Could not find sunshine_state.json file path")
            return
        
        state_file = data['sunshine_file_path']
        device_to_del = entry_to_delete.content.controls[0].value
        snack_bar_text = f"Successfully deleted '{device_to_del}'"
        snack_bar_color = ft.Colors.GREEN_500

        try:
            with open(state_file, 'r') as f:
                data = json.load(f)
            if data:
                entries = data['root']['named_devices']
                if not entries:
                    set_info_text("No devices found")
                    return
                new_devices_list = [device for device in entries if device['name'] != device_to_del]
                data['root']['named_devices'] = new_devices_list
                
                with open(state_file, 'w') as f:
                    json.dump(data, f, indent=4)
                
                if not new_devices_list:
                    set_info_text("No devices found")
        except Exception as e:
            set_info_text(f"Could not delete: {e}")
            snack_bar_text = f"Could not delete: {e}"
            snack_bar_color = ft.Colors.RED_500

        snack_bar = ft.SnackBar(
            ft.Text(snack_bar_text, weight=ft.FontWeight.W_600, color=ft.Colors.BLACK),
            bgcolor=snack_bar_color,
            behavior=ft.SnackBarBehavior.FLOATING,
            margin=7,
            shape=ft.RoundedRectangleBorder(radius=12),
            show_close_icon=True
        )

        page.open(snack_bar)
        # No need for page.update() as that happens in the DeviceEntry class
        

    def load_devices(e=None):
        nonlocal DATA_FILE, page, device_entries_listview, info_text_container
        global colors, sizes, border_radius
        
        # Deleting all entries on screen and making info text non-visible just in case 
        device_entries_listview.controls = []
        info_text_container.visible = False
        spacer.visible = False
        device_entries_listview.visible = True
        update_sunshine_file_path = False

        # User selected file through file picker
        if e is not None and getattr(e, "files", None):
            sunshine_file_path = e.files[0].path
            if not sunshine_file_path.endswith("sunshine_state.json"):
                set_info_text("File name must be sunshine_state.json")
                return
            update_sunshine_file_path = True
        # Program trying to load up file at startup
        else:
            if not os.path.exists(DATA_FILE):
                set_info_text("No sunshine_state.json file selected")
                return
            try:
                with open(DATA_FILE, 'r') as f:
                    data = json.load(f)
            except Exception as e:
                set_info_text(f"The data file could not be loaded: {e}")
                return
            
            if "sunshine_file_path" not in data:
                set_info_text("No sunshine_state.json file selected")
                return
            
            sunshine_file_path = data['sunshine_file_path']
            
            if not os.path.exists(sunshine_file_path):
                set_info_text("Selected sunshine_state.json file doesnt exist")
                return
            
            if not sunshine_file_path.endswith('sunshine_state.json'):
                set_info_text("File name must be sunshine_state.json")
                return
        # Attempting to load devices
        try:
            with open(sunshine_file_path, 'r') as f:
                sunshine_data = json.load(f)
                entries = sunshine_data['root']['named_devices']
            added_names = []
            if not entries:
                set_info_text("No devices found")
            for entry in entries:
                name = entry['name']
                if name in added_names:
                    continue
                new_entry = DeviceEntry(entry['name'], colors, sizes, border_radius, device_entries_listview, delete_from_file)
                device_entries_listview.controls.append(new_entry)
                added_names.append(name)
            page.update()
        except Exception as e:
            set_info_text(f"Devices could not be loaded: {e}")
            return
        if update_sunshine_file_path:
            data = {}
            try:
                if os.path.exists(DATA_FILE):
                    with open(DATA_FILE, 'r') as f:
                        data = json.load(f)
                data['sunshine_file_path'] = sunshine_file_path
                with open(DATA_FILE, 'w') as f:
                    json.dump(data, f, indent=4)
            except Exception as e:
                set_info_text(f"Could not update sunshine file path: {e}")
                return

    def generate_name(length=12):
        nonlocal DATA_FILE

        chars = string.ascii_letters + string.digits + string.punctuation
        name = ''.join(random.choice(chars) for _ in range(length))

        try:
            data = {}
            generated_names = []
            if os.path.exists(DATA_FILE):
                with open(DATA_FILE, 'r') as f:
                    data = json.load(f)
            if "generated_names" in data:
                generated_names = data['generated_names']
            while name in generated_names:
                name = ''.join(random.choice(chars) for _ in range(length))
        except Exception as e:
            return f"Error: {e}"
        
        return name

    def generate_name_callback(e):
        nonlocal name_generator_text
        
        name_generator_text.value = generate_name()
        e.page.update()

    def copy_name(e):
        nonlocal DATA_FILE, name_generator_text, page
        global sizes

        name = name_generator_text.value
        data = {}
        generated_names = []
        snack_bar_text = "Copied to clipboard"
        snack_bar_color = ft.Colors.GREEN_500

        try:
            if os.path.exists(DATA_FILE):
                with open(DATA_FILE, 'r') as f:
                    data = json.load(f)
                if "generated_names" in data:
                    generated_names = data['generated_names']
            
            # Preventing multiple copies of same name in list if user spams copy button
            if name not in generated_names:
                generated_names.append(name)
                data['generated_names'] = generated_names
                with open(DATA_FILE, 'w') as f:
                    json.dump(data, f, indent=4)
        except Exception as e:
            snack_bar_text = f"Error: {e}"
            snack_bar_color = ft.Colors.RED_500

        # Only copy if there was no error
        if snack_bar_color == ft.Colors.GREEN_500:
            e.page.set_clipboard(name)
        
        snack_bar = ft.SnackBar(
            ft.Text(snack_bar_text, weight=ft.FontWeight.W_600, color=ft.Colors.BLACK),
            bgcolor=snack_bar_color,
            behavior=ft.SnackBarBehavior.FLOATING,
            margin=7,
            shape=ft.RoundedRectangleBorder(radius=12),
            show_close_icon=True
        )

        page.open(snack_bar)
        page.update()

    def handle_name_generator_hover(e: ft.HoverEvent):
        nonlocal name_generator_container
        global colors

        if e.data == 'true':
            name_generator_container.bgcolor = colors.secondary_3
        else:
            name_generator_container.bgcolor = colors.secondary_2
        name_generator_container.update()

    # BASE_DIR needed for packaged app to correctly find files
    if getattr(sys, 'frozen', False):
        BASE_DIR = os.path.dirname(sys.executable)
    else:
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    DATA_FILE = os.path.join(BASE_DIR, "data.json")

    page.title = "Sunshine Device Remover"
    page.window.width = 385
    page.window.height = 580
    page.padding = 12
    page.bgcolor = colors.secondary
    page.window.center()
    page.theme = ft.Theme(
        scrollbar_theme=ft.ScrollbarTheme(
            thickness=5.0,
            radius=border_radius,
        )
    )

    name_generator_heading = ft.Text(
        "Name Generator",
        size=sizes.medium_large,
        weight=ft.FontWeight.W_600,
        color=colors.primary,
    )

    name_generator_text = ft.Text(
        generate_name(),
        size=sizes.medium,
        weight=ft.FontWeight.W_400
    )

    regenerate_button = ft.IconButton(
        ft.Icons.REFRESH,
        icon_color=colors.primary,
        icon_size=sizes.large,
        on_click=generate_name_callback
    )
    copy_button = ft.IconButton(
        ft.Icons.COPY_ROUNDED,
        icon_color=colors.primary,
        icon_size=sizes.large,
        on_click=copy_name
    )

    name_generator_row = ft.Row(
        [
            name_generator_text,
            ft.Row(
                [regenerate_button, copy_button],
                alignment=ft.MainAxisAlignment.END,
                spacing=0
            ),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        expand=True
    )
    name_generator_container = ft.Container(
        content=name_generator_row,
        bgcolor=colors.secondary_2,
        padding=8,
        border_radius=border_radius,
        on_hover=handle_name_generator_hover,
        animate = ft.Animation(duration=200, curve=ft.AnimationCurve.EASE_IN_OUT)
    )
    name_generator_column = ft.Column(
        [name_generator_heading, name_generator_container],
        spacing=12
    )

    divider = ft.Divider(color=ft.Colors.with_opacity(0.2, ft.Colors.WHITE))

    device_remover_heading = ft.Text(
        "Device Remover",
        size=sizes.medium_large,
        weight=ft.FontWeight.W_600,
        color=colors.primary
    )
    refresh_button = ft.IconButton(
        ft.Icons.REFRESH,
        icon_color=colors.primary,
        icon_size=sizes.large,
        on_click=load_devices
    )
    select_file_button = ft.IconButton(
        ft.Icons.FOLDER_OPEN,
        icon_color=colors.primary,
        icon_size=sizes.large,
        on_click=lambda e: file_picker.pick_files(
            allow_multiple=False,
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["json"]
        )
    )
    top_row_buttons = ft.Row(
        [select_file_button, refresh_button],
        spacing=0
    )
    device_remover_top_row = ft.Row(
        [device_remover_heading, top_row_buttons],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
    )

    info_text = ft.Text(
        "No sunshine_state.json file selected",
        size=sizes.large,
        weight=ft.FontWeight.W_400,
        color="#7B7B7B",
        text_align=ft.TextAlign.CENTER
    )

    info_text_container = ft.Container(
        content=info_text,
        alignment=ft.alignment.center,
        visible=False
    )

    device_entries_listview = ft.ListView(
        [],
        spacing=12,
        expand=True,
    )

    spacer = ft.Text() # Just a filler so that when alignment is set to SPACE_BETWEEN this fills the end space
    spacer.visible = False
    device_remover_column = ft.Column(
        [device_remover_top_row, device_entries_listview, info_text_container, spacer],
        spacing=12,
        expand=True,
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN # So that when info_text_container is set to visible its text appears in the middle. Doesnt affect list view because it has expand
    )

    file_picker = ft.FilePicker()
    file_picker.on_result = load_devices
    page.overlay.append(file_picker)
    page.add(name_generator_column, divider, device_remover_column)
    load_devices()

ft.app(target=main)