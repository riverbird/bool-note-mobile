from datetime import datetime

from flet import Column, Row, Icons, Colors, padding
from flet.core import border
from flet.core.border import BorderSide, BorderSideStrokeAlign
from flet.core.container import Container
from flet.core.icon_button import IconButton
from flet.core.list_view import ListView
from flet.core.navigation_bar import NavigationBar, NavigationBarDestination
from flet.core.pagelet import Pagelet
from flet.core.progress_ring import ProgressRing
from flet.core.snack_bar import SnackBar
from flet.core.text import Text
from flet.core.types import FontWeight, MainAxisAlignment, CrossAxisAlignment

from api_request import APIRequest
from note_type import NoteType


class MainView(Column):
    def __init__(self, page):
        super().__init__()
        self.page = page

        # self.drawer = NavigationDrawer(
        #     position=NavigationDrawerPosition.START,
        #     controls=[Container(
        #         content=NavControl(page),
        #         expand=1,
        #         padding=0,
        #         margin=0,
        #         )]
        # )

        content = self.build_interface()
        pagelet = Pagelet(
            navigation_bar=NavigationBar(
                destinations=[
                    NavigationBarDestination(icon=Icons.TIMELINE_OUTLINED,
                                             selected_icon=Icons.TIMELINE,
                                             label="近期笔记",
                                             adaptive=True),
                    NavigationBarDestination(icon=Icons.CATEGORY_OUTLINED,
                                             selected_icon=Icons.CATEGORY,
                                             label="笔记本",
                                             adaptive=True),
                ],
                height=60,
                selected_index=0,
                on_change=self.on_navigation_bar_change
            ),
            content=content,
            # drawer=self.drawer,
            width=self.page.width,
            height=self.page.height,
            expand=True,
            adaptive=True,
        )
        self.controls = [pagelet]
        self.query_note_list()

    def on_navigation_bar_change(self, event):
        match event.control.selected_index:
            case 0:
                self.page.go('/main_view')
            case 1:
                self.page.go('/notebook_view')

    def query_note_list(self):
        self.note_list.controls.clear()
        token = self.page.client_storage.get('token')
        user_id = self.page.client_storage.get('user_id')
        notes = APIRequest.query_notes(token, user_id)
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

    def query_summary_info(self):
        dct_info = {}
        token = self.page.client_storage.get('token')
        dct_ret = APIRequest.query_user_info(token)
        dct_info['nickname'] = dct_ret.get('nick_name', '用户名')

        dct_ret = APIRequest.query_todolist(token)
        todo_data = dct_ret[0].get('todo_data')
        dct_info['num_all'] = todo_data[0].get("count")
        dct_info['num_today'] = todo_data[1].get("count")
        dct_info['num_7days'] = todo_data[3].get("count")
        dct_info['num_expired'] = todo_data[2].get("count")
        return dct_info

    def nav_to_list(self, selected_nav, e):
        progress_ring = ProgressRing(width=32, height=32, stroke_width=2)
        progress_ring.top = self.page.height / 2 - progress_ring.height / 2
        progress_ring.left = self.page.width / 2 - progress_ring.width / 2
        e.control.page.overlay.append(progress_ring)
        e.control.page.update()

        list_name = selected_nav
        if selected_nav == 'today':
            list_title = '今天'
        elif selected_nav == 'all':
            list_title = '所有'
        elif selected_nav == 'future':
            list_title = '未来七天'
        elif selected_nav == 'expired':
            list_title = '已过期'
        else:
            list_title = '未知'
        # token = self.page.client_storage.get('token')
        # ctn_tasklist = Container(content=TaskListControl(token,
        #                                                  list_name,
        #                                                  list_title,
        #                                                  False),
        #                          expand=4,
        #                          # height=600,
        #                          padding=padding.only(left=10, top=10, right=20),
        #                          )
        # ctn_nav = Container(content=NavControl(token),
        #                     # width=300,
        #                     expand=1,
        #                     padding=padding.only(right=10, top=10),
        #                     bgcolor=Colors.WHITE,
        #                     )
        # rows_main = Row([ctn_nav,
        #                  ctn_tasklist,
        #                  ],
        #                 alignment=MainAxisAlignment.SPACE_AROUND,
        #                 vertical_alignment=CrossAxisAlignment.START,
        #                 )
        # ctn_main = Container(content=rows_main,
        #                      expand=True,
        #                      )
        # self.page.add(ctn_main)
        # self.page.update()
        self.page.client_storage.set('list_name', list_name)
        self.page.client_storage.set('list_title', list_title)
        self.page.client_storage.set('list_show_finished', False)
        self.page.go(f'/tasklist?id={list_name}')
        progress_ring.visible = False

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

    def on_menu_click(self, e):
        self.drawer.open = True
        e.control.page.update()

    def open_drawer(self, e):
        if self.page:
            if self.drawer not in self.page.controls:
                # self.page.add(self.drawer)
                # self.page.views.append(self.drawer)
                # self.page.controls.append(self.drawer)
                # self.page.overlay.append(self.drawer)
                pass
            # self.drawer.open = True
            # self.page.open(self.drawer)
            # self.drawer.open = True
            # self.page.drawer = self.drawer
            # self.page.drawer.open = True
            # self.page.open(self.page.drawer)
            self.drawer.open = True
            self.page.update()
            # self.drawer.update()

    # def did_mount(self):
    #     self.page.drawer = self.drawer

    def build_interface(self):
        # 标题栏
        title_bar = Container(
            content=Row(
                controls=[
                    IconButton(icon=Icons.MENU,
                               icon_color=Colors.WHITE),
                    Text('布尔笔记', size=20, weight=FontWeight.BOLD, color=Colors.WHITE),
                    Container(expand=True),
                    IconButton(icon=Icons.REFRESH,
                               icon_color=Colors.WHITE,
                               on_click=self.on_button_refresh_click),
                    IconButton(icon=Icons.SEARCH,
                               icon_color=Colors.WHITE),
                ]
            ),
            height=45,
            bgcolor=Colors.BLUE_600,
            padding=padding.all(0),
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
