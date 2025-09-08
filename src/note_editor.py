# coding:utf-8
import json

import httpx
from flet.core import padding
from flet.core.app_bar import AppBar
from flet.core.bottom_app_bar import BottomAppBar
from flet.core.bottom_sheet import BottomSheet
from flet.core.colors import Colors
from flet.core.column import Column
from flet.core.container import Container
from flet.core.form_field_control import InputBorder
from flet.core.icon_button import IconButton
from flet.core.icons import Icons
from flet.core.row import Row
from flet.core.safe_area import SafeArea
from flet.core.snack_bar import SnackBar
from flet.core.text import Text
from flet.core.text_button import TextButton
from flet.core.textfield import TextField
from flet.core.types import ScrollMode, CrossAxisAlignment, FontWeight

from components.custom_text_field import CustomTextField
from note_type import NoteType
from select_notebook_view import SelectNotebookView


class NoteEditorView(Column):
    def __init__(self, page, note_info, notebook_info=None):
        super().__init__()
        self.page = page
        self.note_info = note_info
        self.notebook_info = notebook_info
        self.dest_notebook_id = None
        self.dest_notebook_name = None

        self.page.floating_action_button = None
        self.page.navigation_bar = None

        self.page.appbar = AppBar(
            title=Text('编辑笔记'),
            bgcolor=Colors.BLUE,
            color=Colors.WHITE,
            leading=IconButton(
                icon=Icons.SAVE,
                tooltip='保存并返回',
                on_click=self.on_button_save_click,
            ),
            actions=[
                IconButton(
                    icon=Icons.CANCEL,
                    tooltip='取消保存',
                    on_click=self.on_button_cancel_click
                ),
            ],
        )
        self.page.bottom_appbar = BottomAppBar(
            bgcolor=Colors.BLUE,
            content=Row(
                controls=[
                    IconButton(
                        icon=Icons.UNDO,
                        icon_color=Colors.WHITE,
                        tooltip='撤销',
                        on_click=self.on_button_undo_click
                    ),
                    IconButton(
                        icon=Icons.REDO,
                        icon_color=Colors.WHITE,
                        tooltip='重做',
                        on_click=self.on_button_redo_click
                    ),
                ]
            )
        )
        self.page.floating_action_button = None
        # self.controls = [self.build_interface()]
        self.page.run_task(self.build_interface)

    async def on_button_save_click(self, e):
        str_title = self.edit_title.value
        str_content = self.editor.value
        if not str_title or not str_content:
            snack_bar = SnackBar(Text("标题或正文不得为空!"))
            e.control.page.overlay.append(snack_bar)
            snack_bar.open = True
            e.control.page.update()
            return
        token = await self.page.client_storage.get_async('token')
        user_id = await self.page.client_storage.get_async('user_id')
        headers = {"Authorization": f'Bearer {token}'}
        note_content_list = ['content', 'content', 'content', 'content', 'rich_content',
                             'table_content', 'outline_content', 'picture_content', 'outline_content',
                             'picture_content',
                             'outline_content']
        if self.note_info is None:
            # resp = APIRequest.add_note(
            #     self.page.client_storage.get('token'),
            #     self.page.client_storage.get('user_id'),
            #     self.dest_notebook_id,
            #     str_title,
            #     str_content,
            #     NoteType.TextNote.value
            # )
            note_content_field = note_content_list[NoteType.TextNote.value]
            user_input = {'user': user_id,
                          'notebook': self.dest_notebook_id,
                          'title': str_title,
                          note_content_field: str_content,
                          'note_type': NoteType.TextNote.value
            }
            url = 'https://restapi.10qu.com.cn/note_detail/'
            try:
                async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                    resp = await client.post(
                        url,
                        headers=headers,
                        json=user_input,
                    )
                    resp.raise_for_status()
            except httpx.HTTPError as ex:
                snack_bar = SnackBar(Text(f"笔记保存失败:{str(ex)}"))
                e.control.page.overlay.append(snack_bar)
                snack_bar.open = True
                e.control.page.update()
        else:
            # resp = APIRequest.update_note(
            #     self.page.client_storage.get('token'),
            #     self.note_info.get('id'),
            #     self.page.client_storage.get('user_id'),
            #     self.note_info.get('notebook'),
            #     str_title,
            #     str_content,
            #     self.note_info.get('note_type'),
            #     self.note_info.get('favorite', False),
            #     self.note_info.get('delete_flag', False),
            #     self.note_info.get('top_flag', False)
            # )
            url = f'https://restapi.10qu.com.cn/note_detail/{self.note_info.get('id')}/'
            note_content_field = note_content_list[self.note_info.get('note_type')]
            user_input = {
                'user': user_id,
                'notebook': self.note_info.get('notebook'),
                'title': str_title,
                note_content_field: str_content,
                'note_type': self.note_info.get('note_type'),
                'favorite': self.note_info.get('favorite', False),
                'delete_flag': self.note_info.get('delete_flag', False),
                'top_flag': self.note_info.get('top_flag', False)
            }
            try:
                async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                    resp = await client.put(
                        url,
                        headers=headers,
                        json=user_input,
                    )
                    resp.raise_for_status()
            except httpx.HTTPError as ex:
                snack_bar = SnackBar(Text(f"笔记保存失败:{str(ex)}"))
                e.control.page.overlay.append(snack_bar)
                snack_bar.open = True
                e.control.page.update()
        if resp.status_code not in [200, 201]:
            snack_bar = SnackBar(Text("笔记保存失败!"))
            e.control.page.overlay.append(snack_bar)
            snack_bar.open = True
            e.control.page.update()

        # 跳转至主界面
        # self.page.go('/main_view')
        self.page.controls.clear()
        from main_view import MainView
        page_view = SafeArea(
            MainView(self.page),
            adaptive=True,
            expand=True
        )
        self.page.controls.append(page_view)
        self.page.update()

    def on_button_undo_click(self, e):
        self.editor.undo()

    def on_button_redo_click(self, e):
        self.editor.redo()

    def on_button_cancel_click(self, e):
        # self.page.go('/main_view')
        self.page.controls.clear()
        from main_view import MainView
        page_view = SafeArea(
            MainView(self.page),
            adaptive=True,
            expand=True
        )
        self.page.controls.append(page_view)
        self.page.update()

    def on_btn_notebook_select(self, e):
        def on_back_click(ex):
            selected_notebook_info = select_notebook_view.data
            self.dest_notebook_id = selected_notebook_info.get('id')
            self.dest_notebook_name = selected_notebook_info.get('name')
            self.btn_notebook.text = f'个人笔记:/{self.dest_notebook_name}/',
            bs.open = False
            e.page.overlay.clear()
            e.control.update()
            e.control.page.update()

        # 目录选择
        select_notebook_view = SelectNotebookView(self.page)
        # 标题栏
        title_bar = Container(
            content=Row(
                controls=[
                    IconButton(icon=Icons.ARROW_BACK,
                               icon_color=Colors.WHITE,
                               on_click=on_back_click,
                               ),
                    Text('选择笔记本',
                         size=20,
                         weight=FontWeight.BOLD,
                         color=Colors.WHITE
                         ),
                ]
            ),
            height=45,
            border_radius=3,
            bgcolor=Colors.BLUE_600,
            padding=padding.all(0),
        )

        bs = BottomSheet(
            content=Container(
                content=Column(
                    controls=[
                        title_bar,
                        select_notebook_view
                    ],
                    horizontal_alignment=CrossAxisAlignment.CENTER,
                    tight=True,
                ),
                adaptive=True,
                border_radius=2,
                padding=15,
            ),
            use_safe_area=True,
            open=True,
        )
        e.page.overlay.append(bs)
        e.control.update()
        e.control.page.update()

    async def __query_notebooks(self):
        cached_notebook_list_value = await self.page.client_storage.get_async('default_notebook_list')
        cached_notebook_list = json.loads(cached_notebook_list_value) if cached_notebook_list_value else []
        if cached_notebook_list:
            return cached_notebook_list
        token = await self.page.client_storage.get_async('token')
        user_id = await self.page.client_storage.get_async('user_id')
        headers = {"Authorization": f'Bearer {token}'}
        url = f'https://restapi.10qu.com.cn/notebook?user={user_id}'

        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                resp = await client.get(
                    url,
                    headers=headers,
                )
                resp.raise_for_status()
                data = resp.json()
                notebooks_list = data.get('results')
                if not notebooks_list:
                    return []
                cached_notebook_list_str = json.dumps(notebooks_list)
                await self.page.client_storage.set_async('default_notebook_list', cached_notebook_list_str)
                return notebooks_list
        except httpx.HTTPError as e:
            snack_bar = SnackBar(Text(f"查询笔记本列表请求失败，请刷新重试。{str(e)}"))
            self.page.overlay.append(snack_bar)
            snack_bar.open = True
            self.page.update()
            return []

    async def __query_notebook_by_id(self, notebook_id):
        token = await self.page.client_storage.get_async('token')
        headers = {"Authorization": f'Bearer {token}'}
        url = f'https://restapi.10qu.com.cn/notebook/{notebook_id}/'
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                resp = await client.get(
                    url,
                    headers=headers,
                )
                resp.raise_for_status()
                if resp.status_code != 200:
                    snack_bar = SnackBar(Text("查询指定笔记本请求失败，请刷新重试。"))
                    self.page.overlay.append(snack_bar)
                    snack_bar.open = True
                    self.page.update()
                    return {}
                notebook_info = resp.json()
                return notebook_info
        except httpx.HTTPError as e:
            snack_bar = SnackBar(Text(f"查询笔记本列表请求失败，请刷新重试。{str(e)}"))
            self.page.overlay.append(snack_bar)
            snack_bar.open = True
            self.page.update()
            return {}

    async def build_interface(self):
        # 标题及内容
        self.edit_title = TextField(
            value=self.note_info.get('title') if self.note_info else None,
            hint_text='标题',
            border=InputBorder.UNDERLINE,
            border_color=Colors.BLACK26,
        )
        if self.note_info is not None:
            match NoteType(self.note_info.get('note_type')):
                case NoteType.MarkdownNote:
                    self.editor = CustomTextField(
                        value=self.note_info.get('content'),
                        multiline=True,
                        show_cursor=True,
                        expand=True,
                    )
                case _:
                    self.editor = CustomTextField(
                        value=self.note_info.get('content'),
                        multiline=True,
                        expand=True
                    )
        else:
            self.editor = CustomTextField(
                value='',
                hint_text='正文',
                multiline=True,
                expand=True,
            )
        # 目录
        if self.note_info is None:
            if self.notebook_info is None:
                notebook_list = await self.__query_notebooks()
                if notebook_list:
                    notebook_info = notebook_list[0]
                    self.dest_notebook_name = notebook_info.get('name')
                    self.btn_notebook = TextButton(
                        f'个人笔记:/{self.dest_notebook_name}/',
                        on_click=self.on_btn_notebook_select,
                    )
                    self.dest_notebook_id = notebook_info.get('id')
                else:
                    self.btn_notebook = TextButton(
                        '个人笔记:/',
                        on_click=self.on_btn_notebook_select,
                    )
            else:
                notebook_info = self.notebook_info
                self.dest_notebook_name = notebook_info.get('name')
                self.btn_notebook = TextButton(
                    f'个人笔记:/{self.dest_notebook_name}/',
                    on_click=self.on_btn_notebook_select,
                )
                self.dest_notebook_id = notebook_info.get('id')
        else:
            notebook_id = self.note_info.get('notebook')
            notebook_info = await self.__query_notebook_by_id(notebook_id)
            if notebook_info:
                self.dest_notebook_name = notebook_info.get('name')
                self.btn_notebook = TextButton(
                    f'个人笔记:/{self.dest_notebook_name}/',
                    on_click=self.on_btn_notebook_select,
                )
                self.dest_notebook_id = notebook_info.get('id')
            else:
                # notebook_list = APIRequest.query_notebooks(
                #     self.page.client_storage.get('token'),
                #     self.page.client_storage.get('user_id')
                # )
                notebook_list = await self.__query_notebooks()
                if notebook_list:
                    notebook_info = notebook_list[0]
                    self.dest_notebook_name = notebook_info.get('name')
                    self.btn_notebook = TextButton(
                        f'个人笔记:/{self.dest_notebook_name}/',
                        on_click=self.on_btn_notebook_select,
                    )
                    self.dest_notebook_id = notebook_info.get('id')
                else:
                    self.btn_notebook = TextButton(
                        '个人笔记:/',
                        on_click=self.on_btn_notebook_select,
                    )
        # 布局
        cols_body = Column(
            controls=[
                self.edit_title,
                self.btn_notebook,
                Column(
                    controls=[self.editor],
                    expand=True,
                    scroll=ScrollMode.AUTO,
                )
            ],
        )
        # return cols_body
        self.controls = [cols_body]
        self.page.update()
