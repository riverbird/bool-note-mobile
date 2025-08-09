from flet.core import padding
from flet.core.alert_dialog import AlertDialog
from flet.core.colors import Colors
from flet.core.column import Column
from flet.core.container import Container
from flet.core.divider import Divider
from flet.core.icon_button import IconButton
from flet.core.icons import Icons
from flet.core.row import Row
from flet.core.snack_bar import SnackBar
from flet.core.text import Text
from flet.core.text_button import TextButton
from flet.core.textfield import TextField
from flet.core.types import MainAxisAlignment, ScrollMode

from api_request import APIRequest
from note_type import NoteType


class NoteEditorView(Column):
    def __init__(self, page, note_id):
        super().__init__()
        self.page = page
        self.note_info = self.get_note_info(note_id)

        self.controls = [self.build_interface()]

    def get_note_info(self, note_id):
        token = self.page.client_storage.get('token')
        note_info = APIRequest.query_note_by_id(token, note_id)
        return note_info

    def on_button_back_click(self, e):
        str_title = self.edit_title.value
        str_content = self.editor.value
        resp = APIRequest.update_note(self.page.client_storage.get('token'),
                               self.note_info.get('id'),
                               self.page.client_storage.get('user_id'),
                               self.note_info.get('notebook'),
                               str_title,
                               str_content,
                               self.note_info.get('note_type'),
                               self.note_info.get('favorite', False),
                               self.note_info.get('delete_flag', False),
                               self.note_info.get('top_flag', False))
        if resp.status_code != 200:
            snack_bar = SnackBar(Text("笔记保存失败!"))
            e.control.page.overlay.append(snack_bar)
            snack_bar.open = True
            e.control.page.update()
        self.page.go('/main_view')

    def build_interface(self):
        # 标题栏
        title_bar = Container(
            content=Row(
                controls=[
                    IconButton(icon=Icons.ARROW_BACK,
                               icon_color=Colors.WHITE,
                               on_click=self.on_button_back_click),
                    IconButton(icon=Icons.MORE, icon_color=Colors.WHITE),
                ],
                alignment=MainAxisAlignment.SPACE_BETWEEN
            ),
            height=45,
            bgcolor=Colors.BLUE_600,
            padding=padding.all(0),
        )

        # 标题及内容
        self.edit_title = TextField(value=self.note_info.get('title'))
        match NoteType(self.note_info.get('note_type')):
            case NoteType.MarkdownNote:
                self.editor = TextField(
                    value=self.note_info.get('content'),
                    multiline=True,
                    show_cursor=True,
                    expand=True,
                )
            case _:
                self.editor = TextField(
                    value=self.note_info.get('content'),
                    multiline=True,
                    expand=True
                )
        # 布局
        cols_body = Column(
            controls=[
                title_bar,
                self.edit_title,
                Column(controls=[self.editor],
                       auto_scroll=True,
                       scroll=ScrollMode.AUTO)
            ],
        )
        return cols_body
