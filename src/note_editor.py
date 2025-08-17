from flet.core import padding
from flet.core.bottom_sheet import BottomSheet
from flet.core.colors import Colors
from flet.core.column import Column
from flet.core.container import Container
from flet.core.form_field_control import InputBorder
from flet.core.icon_button import IconButton
from flet.core.icons import Icons
from flet.core.row import Row
from flet.core.snack_bar import SnackBar
from flet.core.text import Text
from flet.core.text_button import TextButton
from flet.core.textfield import TextField
from flet.core.types import MainAxisAlignment, ScrollMode, CrossAxisAlignment, FontWeight

from src.api_request import APIRequest
from components.custom_text_field import CustomTextField
from note_type import NoteType
from select_notebook_view import SelectNotebookView


class NoteEditorView(Column):
    def __init__(self, page, note_id):
        super().__init__()
        self.page = page
        self.note_info = self.get_note_info(note_id) if note_id else None
        self.dest_notebook_id = None
        self.dest_notebook_name = None

        self.controls = [self.build_interface()]

    def get_note_info(self, note_id):
        token = self.page.client_storage.get('token')
        note_info = APIRequest.query_note_by_id(token, note_id)
        return note_info

    def on_button_save_click(self, e):
        str_title = self.edit_title.value
        str_content = self.editor.value
        if not str_title or not str_content:
            snack_bar = SnackBar(Text("标题或正文不得为空!"))
            e.control.page.overlay.append(snack_bar)
            snack_bar.open = True
            e.control.page.update()
            return
        if self.note_info is None:
            resp = APIRequest.add_note(
                self.page.client_storage.get('token'),
                self.page.client_storage.get('user_id'),
                self.dest_notebook_id,
                str_title,
                str_content,
                NoteType.TextNote.value
            )
        else:
            resp = APIRequest.update_note(
                self.page.client_storage.get('token'),
                self.note_info.get('id'),
                self.page.client_storage.get('user_id'),
                self.note_info.get('notebook'),
                str_title,
                str_content,
                self.note_info.get('note_type'),
                self.note_info.get('favorite', False),
                self.note_info.get('delete_flag', False),
                self.note_info.get('top_flag', False)
            )
        if resp.status_code not in [200, 201]:
            snack_bar = SnackBar(Text("笔记保存失败!"))
            e.control.page.overlay.append(snack_bar)
            snack_bar.open = True
            e.control.page.update()
        self.page.go('/main_view')

    def on_button_undo_click(self, e):
        self.editor.undo()

    def on_button_redo_click(self, e):
        self.editor.redo()

    def on_button_cancel_click(self, e):
        self.page.go('/main_view')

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
                    controls=[title_bar, select_notebook_view],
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
        # pass

    def build_interface(self):
        # 标题栏
        title_bar = Container(
            content=Row(
                controls=[
                    IconButton(icon=Icons.SAVE,
                               icon_color=Colors.WHITE,
                               on_click=self.on_button_save_click),
                    Container(expand=True),
                    IconButton(icon=Icons.UNDO,
                               icon_color=Colors.WHITE,
                               on_click=self.on_button_undo_click),
                    IconButton(icon=Icons.REDO,
                               icon_color=Colors.WHITE,
                               on_click=self.on_button_redo_click),
                    IconButton(icon=Icons.CANCEL,
                               icon_color=Colors.WHITE,
                               on_click=self.on_button_cancel_click),
                ],
                alignment=MainAxisAlignment.SPACE_BETWEEN
            ),
            height=45,
            border_radius=3,
            bgcolor=Colors.BLUE_600,
            padding=padding.all(0),
        )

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
                height=self.page.height - 150,
            )
        # 目录
        if self.note_info is None:
            notebook_list = APIRequest.query_notebooks(
                self.page.client_storage.get('token'),
                self.page.client_storage.get('user_id')
            )
            if notebook_list:
                notebook_info = notebook_list[0]
                self.dest_notebook_name = notebook_info.get('name')
                self.btn_notebook = TextButton(
                    f'个人笔记:/{self.dest_notebook_name}/',
                    on_click = self.on_btn_notebook_select,
                )
                self.dest_notebook_id = notebook_info.get('id')
            else:
                self.btn_notebook = TextButton(
                    '个人笔记:/',
                    on_click = self.on_btn_notebook_select,
                )
        else:
            notebook_id = self.note_info.get('notebook')
            notebook_info = APIRequest.query_notebook_by_id(
                self.page.client_storage.get('token'),
                notebook_id,
            )
            if notebook_info:
                self.dest_notebook_name = notebook_info.get('name')
                self.btn_notebook = TextButton(
                    f'个人笔记:/{self.dest_notebook_name}/',
                    on_click=self.on_btn_notebook_select,
                )
                self.dest_notebook_id = notebook_info.get('id')
            else:
                notebook_list = APIRequest.query_notebooks(
                    self.page.client_storage.get('token'),
                    self.page.client_storage.get('user_id')
                )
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
                title_bar,
                self.edit_title,
                self.btn_notebook,
                Column(
                    controls=[self.editor],
                    # auto_scroll=True,
                    expand=True,
                    scroll=ScrollMode.AUTO,
                )
            ],
        )
        return cols_body
