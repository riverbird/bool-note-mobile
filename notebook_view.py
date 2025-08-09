from datetime import date, datetime

from flet import Column, Icon, Row, \
    Icons, Colors, padding, Card
from flet.core import margin, border
from flet.core.border import Border, BorderSide, BorderSideStrokeAlign
from flet.core.box import BoxShadow
from flet.core.container import Container
from flet.core.expansion_tile import ExpansionTile, TileAffinity
from flet.core.icon_button import IconButton
from flet.core.list_tile import ListTile
from flet.core.list_view import ListView
from flet.core.navigation_bar import NavigationBar, NavigationBarDestination
from flet.core.pagelet import Pagelet
from flet.core.progress_ring import ProgressRing
from flet.core.text import Text
from flet.core.types import FontWeight, MainAxisAlignment, CrossAxisAlignment, ScrollMode

from api_request import APIRequest

class NotebookView(Column):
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
                height=70,
                selected_index=1,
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

    def on_navigation_bar_change(self, event):
        match event.control.selected_index:
            case 0:
                self.page.go('/main_view')
            case 1:
                self.page.go('/notebook_view')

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

    def on_notebook_list_click(self, e):
        notebook_info = e.control.data
        notebook_id = notebook_info.get('id')
        self.page.go(f'/list?id={notebook_id}')

    def add_sub_notebook(self, item_data, parent_node):
        note_children = item_data.get('notebook_children')
        for node in note_children:
            if node.get('notebook_children'):
                tile = ExpansionTile(
                    title=Text(node.get('name')),
                    affinity=TileAffinity.PLATFORM,
                    maintain_state=True,
                    collapsed_text_color=Colors.BLACK,
                    text_color=Colors.BLACK,
                    trailing=Icon(Icons.ARROW_DROP_DOWN),
                    data=node,
                )
                parent_node.controls.append(tile)
                self.add_sub_notebook(node, tile)
            else:
                list_tile = ListTile(
                    title=Text(node.get('name')),
                    data=node,
                    on_click=self.on_notebook_list_click,
                )
                parent_node.controls.append(list_tile)

    def build_notebooks_list(self):
        notebooks_list = APIRequest.query_notebooks(
            self.page.client_storage.get('token'),
            self.page.client_storage.get('user_id')
        )
        tiles = []
        cols = Column(
            adaptive=True,
            width=self.page.width)
        for item in notebooks_list:
            if item.get('parent') is not None:
                continue
            tile = ExpansionTile(
                title=Text(item.get('name')),
                affinity=TileAffinity.PLATFORM,
                maintain_state=True,
                collapsed_text_color=Colors.BLACK,
                text_color=Colors.BLACK,
                trailing=Icon(Icons.ARROW_DROP_DOWN),
                data = item,
            )
            tiles.append(tile)
            self.add_sub_notebook(item, tile)
        cols.controls = tiles
        return cols

    def build_interface(self):
        # 标题栏
        title_bar = Container(
            content=Row(
                controls=[
                    IconButton(icon=Icons.MENU,icon_color=Colors.WHITE),
                    Text('布尔笔记', size=20, weight=FontWeight.BOLD, color=Colors.WHITE),
                    Container(),
                    IconButton(icon=Icons.REFRESH, icon_color=Colors.WHITE),
                    IconButton(icon=Icons.SEARCH, icon_color=Colors.WHITE),
                ]
            ),
            height=45,
            bgcolor=Colors.BLUE_600,
            padding=padding.all(0),
        )

        # 笔记本列表
        self.notebooks_list = self.build_notebooks_list()
        col_notes = Column(
            controls = [
                title_bar,
                self.notebooks_list,
            ],
            alignment=MainAxisAlignment.START,
            horizontal_alignment=CrossAxisAlignment.START,
            adaptive=True,
            auto_scroll=True,
            scroll=ScrollMode.ADAPTIVE,
            width=self.page.width,
        )
        return col_notes
