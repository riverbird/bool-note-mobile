from flet.core import padding
from flet.core.colors import Colors
from flet.core.column import Column
from flet.core.container import Container
from flet.core.icon_button import IconButton
from flet.core.icons import Icons
from flet.core.markdown import Markdown
from flet.core.row import Row
from flet.core.text import Text
from flet.core.textfield import TextField
from flet.core.types import FontWeight, MainAxisAlignment


class NoteDetailView(Column):
    def __init__(self, page, note):
        super().__init__()
        self.page = page
        self.note = note
        self.controls = [self.build_interface()]

    def build_interface(self):
        # 标题栏
        title_bar = Container(
            content=Row(
                controls=[
                    IconButton(icon=Icons.ARROW_BACK,icon_color=Colors.WHITE),
                    IconButton(icon=Icons.MORE, icon_color=Colors.WHITE),
                ],
                alignment=MainAxisAlignment.SPACE_EVENLY
            ),
            height=45,
            bgcolor=Colors.BLUE_600,
            padding=padding.all(0),
        )

        # 标题及内容
        self.edit_title = TextField(value=self.note.get('title'))
        match self.note.get('note_type'):
            case 2:
                self.note_view = Markdown(
                    value=self.note['content'],
                )
            case _:
                self.note_view = Text(value=self.note['content'],
                                      no_wrap=False,
                                      expand=True)
        cols_body = Column(
            controls=[
                title_bar,
                self.edit_title,
                self.note_view,
            ]
        )
