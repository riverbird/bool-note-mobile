from flet.core import padding
from flet.core.colors import Colors
from flet.core.column import Column
from flet.core.container import Container
from flet.core.floating_action_button import FloatingActionButton
from flet.core.icon_button import IconButton
from flet.core.icons import Icons
from flet.core.markdown import Markdown
from flet.core.pagelet import Pagelet
from flet.core.row import Row
from flet.core.snack_bar import SnackBar
from flet.core.text import Text
from flet.core.textfield import TextField
from flet.core.types import MainAxisAlignment, ScrollMode
from flet.core.webview import WebView

from api_request import APIRequest
from note_type import NoteType


class NoteDetailView(Column):
    def __init__(self, page, note_id):
        super().__init__()
        self.page = page
        self.note_id = note_id
        self.note_info = self.get_note_info(note_id)
        content = self.build_interface()
        floating_btn = FloatingActionButton(
            icon=Icons.EDIT_NOTE,
            bgcolor=Colors.BLUE,
            foreground_color=Colors.WHITE,
            data=0,
            # bottom=24,
            # right=16,
            on_click=self.on_fab_pressed,
        )

        pagelet = Pagelet(
            floating_action_button=floating_btn,
            content=content,
            width=self.page.width,
            height=self.page.height,
            expand=True,
            adaptive=True,
        )
        if NoteType(self.note_info.get('note_type')) in [NoteType.RichNote, NoteType.PDFNote]:
            pagelet.floating_action_button = None
        self.controls = [pagelet]

    def get_note_info(self, note_id):
        token = self.page.client_storage.get('token')
        note_info = APIRequest.query_note_by_id(token, note_id)
        return note_info

    def on_fab_pressed(self, e):
        note_type = NoteType(self.note_info.get('note_type'))
        if note_type in [NoteType.TextNote, NoteType.CodeNote, NoteType.MarkdownNote]:
            self.page.go(f'/edit?id={self.note_id}')
        else:
            snack_bar = SnackBar(Text("暂不支持此类笔记编辑!"))
            e.control.page.overlay.append(snack_bar)
            snack_bar.open = True
            e.control.page.update()

    def on_button_back_click(self, e):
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
        self.edit_title = TextField(value=self.note_info.get('title'),
                                    read_only=True)
        match NoteType(self.note_info.get('note_type')):
            case NoteType.MarkdownNote:
                self.note_view = Markdown(
                    value=self.note_info.get('content'),
                    # expand=True,
                )
            case NoteType.RichNote:
                self.note_view = WebView(
                    url="data:text/html;charset=utf-8," + self.note_info.get('rich_content'),
                    height=self.page.height - 110,
                    expand=True,
                )
            case NoteType.PDFNote:
                self.note_view = WebView(
                    url=self.note_info.get('picture_content'),
                    height=self.page.height - 110,
                    expand=True,
                )
            case _:
                self.note_view = Text(
                    value=self.note_info.get('content'),
                    no_wrap=False,
                    # expand=True
                )
        # 布局
        cols_body = Column(
            controls=[
                title_bar,
                self.edit_title,
                Column(controls=[self.note_view],
                       auto_scroll=True,
                       scroll=ScrollMode.AUTO)
            ],
        )
        return cols_body
