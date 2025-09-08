# coding:utf-8
from datetime import datetime

import httpx
from flet import Column, Row, Icons, Colors
from flet.core import border
from flet.core.app_bar import AppBar
from flet.core.border import BorderSide, BorderSideStrokeAlign
from flet.core.container import Container
from flet.core.floating_action_button import FloatingActionButton
from flet.core.icon_button import IconButton
from flet.core.list_view import ListView
from flet.core.progress_bar import ProgressBar
from flet.core.safe_area import SafeArea
from flet.core.snack_bar import SnackBar
from flet.core.text import Text
from flet.core.types import MainAxisAlignment, CrossAxisAlignment

from note_type import NoteType


class NoteListView(Column):
    def __init__(self, page, notebook_info):
        super().__init__()
        self.page = page
        self.notebook_info = notebook_info
        self.notebook_id = notebook_info.get('id')

        notebook_name = self.notebook_info.get('name')
        self.page.appbar = AppBar(
            title=Text(notebook_name, color=Colors.WHITE),
            bgcolor=Colors.BLUE,
            color=Colors.WHITE,
            leading=IconButton(
                icon=Icons.ARROW_BACK,
                icon_color=Colors.WHITE,
                tooltip='返回',
                on_click=self.on_btn_back_click,
            ),
            actions=[
            ],
        )
        self.page.floating_action_button = FloatingActionButton(
            icon=Icons.EDIT_NOTE,
            bgcolor=Colors.BLUE,
            foreground_color=Colors.WHITE,
            data=0,
            on_click=self.on_fab_pressed,
        )
        content = self.build_interface()
        self.page.navigation_bar = None
        self.page.drawer = None
        self.controls = [content]
        self.page.run_task(self.query_note_list)

    async def query_note_list(self):
        self.progress_bar.visible = True
        self.page.update()

        self.note_list.controls.clear()
        token = await self.page.client_storage.get_async('token')
        headers = {"Authorization": f'Bearer {token}'}
        # notes = APIRequest.query_notes_by_notebook(token, self.notebook_id)
        url=f'https://restapi.10qu.com.cn/note/?notebook={self.notebook_id}&delete_flag=false&ordering=-update_time'
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                resp = await client.get(
                    url,
                    headers=headers,
                )
                resp.raise_for_status()
                data = resp.json()
                notes = data.get('results')
                if not notes:
                    self.progress_bar.visible = False
                    self.page.update()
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
        except httpx.HTTPError as e:
            snack_bar = SnackBar(Text(f"查询笔记列表请求失败，请刷新重试。{str(e)}"))
            self.page.overlay.append(snack_bar)
            snack_bar.open = True
        self.progress_bar.visible = False
        self.page.update()

    def on_fab_pressed(self, e):
        self.page.controls.clear()
        from note_editor import NoteEditorView
        page_view = SafeArea(
            NoteEditorView(self.page, None, self.notebook_info),
            adaptive=True,
            expand=True
        )
        self.page.controls.append(page_view)
        self.page.update()

    def on_button_refresh_click(self, e):
        self.page.run_task(self.query_note_list)

    def on_note_item_click(self, e):
        note_data = e.control.data
        note_type = NoteType(note_data.get('note_type'))
        if note_type in [NoteType.TextNote, NoteType.CodeNote,
                         NoteType.MarkdownNote, NoteType.RichNote,
                         NoteType.PDFNote]:
            # 跳转至笔记详情
            self.page.controls.clear()
            from note_detail import NoteDetailView
            page_view = SafeArea(
                NoteDetailView(self.page, note_data),
                adaptive=True,
                expand=True
            )
            self.page.controls.append(page_view)
            self.page.update()
        else:
            snack_bar = SnackBar(Text("暂不支持此类笔记查看!"))
            e.control.page.overlay.append(snack_bar)
            snack_bar.open = True
            e.control.page.update()

    def on_btn_back_click(self, e):
        self.page.controls.clear()
        from notebook_view import NotebookView
        page_view = SafeArea(
            NotebookView(self.page),
            adaptive=True,
            expand=True
        )
        self.page.controls.append(page_view)
        self.page.update()

    def build_interface(self):
        # 笔记列表
        self.note_list = ListView(
            spacing=10,
            padding=20,
            expand=True,
        )

        self.progress_bar = ProgressBar(
            value=None,
            bar_height=3,
            bgcolor=Colors.GREY_100,
            color=Colors.GREY_300,
            width=self.page.width
        )

        col_notes = Column(
            controls = [
                self.progress_bar,
                self.note_list,
            ],
            alignment=MainAxisAlignment.START,
            horizontal_alignment=CrossAxisAlignment.START,
            adaptive=True,
            width=self.page.width,
        )
        return col_notes
