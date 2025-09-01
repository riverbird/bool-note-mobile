# coding:utf-8
from datetime import datetime

import httpx
from flet import Column, Row, Icons, Colors
from flet.core import border
from flet.core.app_bar import AppBar
from flet.core.border import BorderSide, BorderSideStrokeAlign
from flet.core.container import Container
from flet.core.icon_button import IconButton
from flet.core.list_view import ListView
from flet.core.progress_bar import ProgressBar
from flet.core.safe_area import SafeArea
from flet.core.snack_bar import SnackBar
from flet.core.text import Text
from flet.core.types import MainAxisAlignment, CrossAxisAlignment

from note_type import NoteType


class SearchResultView(Column):
    def __init__(self, page, str_keyword):
        super().__init__()
        self.page = page
        self.str_keyword: str = str_keyword

        content = self.build_interface()
        self.controls = [content]
        self.page.appbar = AppBar(
            title=Text(f'搜索结果:{self.str_keyword}'),
            bgcolor=Colors.BLUE,
            color=Colors.WHITE,
            leading=IconButton(
                icon=Icons.ARROW_BACK,
                tooltip='返回',
                on_click=self.on_btn_back_click,
            ),
            actions=[],
        )
        self.page.floating_action_button = None
        self.page.drawer = None
        self.page.navigation_bar = None
        self.page.run_task(self.query_note_list, str_keyword)

    async def query_note_list(self, str_keyword):
        self.note_list.controls.clear()
        # notes = APIRequest.search_note(
        #     self.page.client_storage.get('token'),
        #     self.page.client_storage.get('user_id'),
        #     self.str_keyword
        # )
        self.progress_bar.visible = True
        self.page.update()

        self.note_list.controls.clear()
        token = await self.page.client_storage.get_async('token')
        user_id = await  self.page.client_storage.get_async('user_id')
        req_url = f'https://restapi.10qu.com.cn/note/?search={str_keyword}&user={user_id}&ordering=-create_time'
        headers = {"Authorization": f'Bearer {token}'}
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                resp = await client.get(
                    req_url,
                    headers=headers,
                )
                resp.raise_for_status()
                if resp.status_code != 200:
                    snack_bar = SnackBar(Text("搜索笔记请求失败，请刷新重试。"))
                    self.page.overlay.append(snack_bar)
                    snack_bar.open = True
                    self.progress_bar.visible = False
                    self.page.update()
                    return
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
            snack_bar = SnackBar(Text(f"搜索笔记请求失败，请刷新重试。{str(e)}"))
            self.page.overlay.append(snack_bar)
            snack_bar.open = True
            self.progress_bar.visible = False
            self.page.update()
            return
        self.progress_bar.visible = False
        self.page.update()

    async def on_button_refresh_click(self, e):
        await self.query_note_list(self.str_keyword)

    def on_note_item_click(self, e):
        note_data = e.control.data
        note_id = note_data.get('id')
        note_type = NoteType(note_data.get('note_type'))
        if note_type in [NoteType.TextNote, NoteType.CodeNote,
                         NoteType.MarkdownNote, NoteType.RichNote,
                         NoteType.PDFNote]:
            # self.page.go(f'/view?id={note_id}')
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
        from search_note import SearchNoteView
        page_view = SafeArea(
            SearchNoteView(self.page),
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
            # auto_scroll=True,
            # height=self.page.height - 120
            expand=True,
        )
        self.progress_bar = ProgressBar(
            value=None,
            bar_height=3,
            bgcolor=Colors.GREY_100,
            color=Colors.GREY_300,
            width=self.page.width,
            visible=False,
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
