import flet as ft

class ConfirmButton(ft.ElevatedButton):
    def __init__(self, text, callback, colors, width=95, expand=False):
        super().__init__()
        self.text = text
        self.color = "white"
        self.width = width
        self.expand = expand
        self.bgcolor = {
            ft.ControlState.DEFAULT: colors.primary_2,
            ft.ControlState.HOVERED: colors.primary_3
        }
        self.style = ft.ButtonStyle(
            alignment=ft.alignment.center,
            shape=ft.RoundedRectangleBorder(radius=12),
            padding=ft.Padding(6, 14, 6, 16)
        )
        self.on_click = callback

class CancelButton(ft.OutlinedButton):
    def __init__(self, text, callback, colors, width=95, expand=False):
        super().__init__()
        self.content = ft.Text(text, color=colors.primary)
        self.width = width
        self.expand = expand
        self.style = ft.ButtonStyle(
            alignment=ft.alignment.center,
            shape=ft.RoundedRectangleBorder(radius=12),
            padding=ft.Padding(6, 14, 6, 16),
            side=ft.BorderSide(width=1.5, color=colors.primary)
        )
        self.on_click = callback

class DeviceEntry(ft.Container):
    def __init__(self, name, colors, sizes, border_radius, parent_list, delete_callback):
        super().__init__()
        
        self.parent_list = parent_list
        self.delete_callback = delete_callback
        self.colors = colors

        self.bgcolor = colors.secondary_2
        self.padding = 8
        self.border_radius = border_radius
        self.on_hover = self.handle_hover
        self.animate = ft.Animation(duration=200, curve=ft.AnimationCurve.EASE_IN_OUT)

        self.delete_button = ft.IconButton(
            ft.Icons.DELETE,
            icon_color=ft.Colors.RED_500,
            icon_size=sizes.large,
            on_click=self.open_delete_dialog
        )
        self.name_text = ft.Text(
            name,
            size=sizes.medium,
            weight=ft.FontWeight.W_400
        )

        self.content = ft.Row(
            [
                self.name_text,
                ft.Row(
                    [self.delete_button],
                    alignment=ft.MainAxisAlignment.END,
                    spacing=0
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            expand=True
        )

        self.delete_entry_dialog = ft.AlertDialog(
            title=ft.Text("Confirm delete", weight=ft.FontWeight.W_500),
            content=ft.Text("Are you sure you want to remove this device?", size=sizes.medium),
            bgcolor=colors.secondary_2,
            actions=[
                CancelButton(text="Cancel", callback=self.close_delete_dialog, colors=colors),
                ConfirmButton(text="Delete", callback=self.delete_entry, colors=colors)
            ]
        )

    def open_delete_dialog(self, e=None):
        e.page.open(self.delete_entry_dialog)
        e.page.on_keyboard_event = self.handle_key
        e.page.update()

    def close_delete_dialog(self, e=None):
        e.page.close(self.delete_entry_dialog)
        e.page.update()

    def handle_key(self, e:ft.KeyboardEvent):
        if e.key == "Enter":
            if self.delete_entry_dialog.open:
                self.delete_entry(e)
        elif e.key == "Escape":
            if self.delete_entry_dialog.open:
                self.close_delete_dialog(e)
    
    def delete_entry(self, e=None):
        self.delete_callback(self)
        self.parent_list.controls.remove(self)
        e.page.close(self.delete_entry_dialog)
        e.page.update()

    def handle_hover(self, e: ft.HoverEvent):
        if e.data == 'true':
            self.bgcolor = self.colors.secondary_3
        else:
            self.bgcolor = self.colors.secondary_2
        self.update()