from datetime import datetime

from flet import Column, Row, Icons, Colors, padding
from flet.core import border
from flet.core.border import BorderSide, BorderSideStrokeAlign
from flet.core.container import Container
from flet.core.icon_button import IconButton
from flet.core.list_view import ListView
from flet.core.pagelet import Pagelet
from flet.core.snack_bar import SnackBar
from flet.core.text import Text
from flet.core.types import FontWeight, MainAxisAlignment, CrossAxisAlignment

from api_request import APIRequest
from note_type import NoteType


class NoteListView(Column):
    def __init__(self, page, notebook_id):
        super().__init__()
        self.page = page
        self.notebook_id = notebook_id
        self.notebook_info = APIRequest.query_notebook_by_id(
            self.page.client_storage.get('token'),
            notebook_id
        )

        content = self.build_interface()
        pagelet = Pagelet(
            content=content,
            width=self.page.width,
            height=self.page.height,
            expand=True,
            adaptive=True,
        )
        self.controls = [pagelet]
        self.query_note_list()

    def query_note_list(self):
        self.note_list.controls.clear()
        token = self.page.client_storage.get('token')
        user_id = self.page.client_storage.get('user_id')
        notes = APIRequest.query_notes_by_notebook(token, self.notebook_id)
        if not notes:
            return
        lst_note_type = ['文本笔记', '代码笔记', 'Markdown笔记',
                         '备忘笔记', '富文本笔记', '表格笔记',
                         '大纲笔记', '绘画笔记', '图表笔记',
                         'PDF笔记', '时间轴笔记']
        for note in notes:
            dt_time = datetime.strptime(note.get('update_time'), '%Y-%m-%dT%H:%M:%S.%f')
            str_update_time = dt_time.strftime("%Y-%m-%d %H:%M:%S")
            note_item = Container(
                content=Column(
                    controls=[
                        Row(controls=[
                            Text(value=note.get('title', '--'),
                                 size=15,
                                 color=Colors.BLACK),
                            Text(value=lst_note_type[note.get('note_type')],
                                 size=10,
                                 color=Colors.GREY_600),
                            ],
                            alignment=MainAxisAlignment.SPACE_BETWEEN
                        ),
                        Text(value=str_update_time,
                             size=9,
                             color=Colors.BLUE_600),
                    ],
                ),
                data = note,
                adaptive=True,
                border_radius=2,
                on_click=self.on_note_item_click,
                border=border.only(None, None, None,
                                   BorderSide(1, Colors.GREY_200,BorderSideStrokeAlign.INSIDE))
            )
            self.note_list.controls.append(note_item)

    def on_button_refresh_click(self, e):
        self.query_note_list()

    def on_note_item_click(self, e):
        note_data = e.control.data
        note_id = note_data.get('id')
        note_type = NoteType(note_data.get('note_type'))
        if note_type in [NoteType.TextNote, NoteType.CodeNote,
                         NoteType.MarkdownNote, NoteType.RichNote,
                         NoteType.PDFNote]:
            self.page.go(f'/view?id={note_id}')
        else:
            snack_bar = SnackBar(Text("暂不支持此类笔记查看!"))
            e.control.page.overlay.append(snack_bar)
            snack_bar.open = True
            e.control.page.update()

    def on_btn_back_click(self, e):
        self.page.go('/notebook_view')

    def build_interface(self):
        # 标题栏
        notebook_name = self.notebook_info.get('name')
        title_bar = Container(
            content=Row(
                controls=[
                    IconButton(icon=Icons.ARROW_LEFT,
                               icon_color=Colors.WHITE,
                               on_click=self.on_btn_back_click,
                    ),
                    Text(notebook_name, size=20, weight=FontWeight.BOLD, color=Colors.WHITE),
                ]
            ),
            height=45,
            bgcolor=Colors.BLUE_600,
            # padding=padding.all(0),
        )

        # 笔记列表
        self.note_list = ListView(spacing=10,
                                  padding=20,
                                  # auto_scroll=True,
                                  height=self.page.height - 110)

        col_notes = Column(
            controls = [
                title_bar,
                self.note_list,
            ],
            alignment=MainAxisAlignment.START,
            horizontal_alignment=CrossAxisAlignment.START,
            adaptive=True,
            width=self.page.width,
        )
        return col_notes
