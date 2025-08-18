# coding:utf-8

from flet import Column, Icon, Row, Icons, Colors, padding
from flet.core import border_radius
from flet.core.alert_dialog import AlertDialog
from flet.core.container import Container
from flet.core.divider import Divider
from flet.core.expansion_tile import ExpansionTile, TileAffinity
from flet.core.icon_button import IconButton
from flet.core.image import Image
from flet.core.list_tile import ListTile
from flet.core.navigation_bar import NavigationBar, NavigationBarDestination
from flet.core.navigation_drawer import NavigationDrawer, NavigationDrawerPosition
from flet.core.pagelet import Pagelet
from flet.core.snack_bar import SnackBar
from flet.core.text import Text
from flet.core.text_button import TextButton
from flet.core.textfield import TextField
from flet.core.types import FontWeight, MainAxisAlignment, CrossAxisAlignment, ScrollMode, ImageFit

from src.api_request import APIRequest

class NotebookView(Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.parent_notebook_id = None
        self.parent_notebook_name = None

        self.alignment = MainAxisAlignment.SPACE_BETWEEN,
        self.spacing = 0
        self.tight = True

        # 关于对话框
        self.dlg_about = AlertDialog(
            modal=True,
            title=Text('关于'),
            content=Column(
                controls=[
                    Divider(height=1, color='gray'),
                    Text('布尔笔记v0.1.0'),
                    Text('浙江舒博特网络科技有限公司 出品'),
                    Text('官网: http://https://www.zjsbt.cn/service/derivatives'),
                ],
                alignment=MainAxisAlignment.START,
                width=300,
                height=100,
            ),
            actions=[TextButton("确定", on_click=self.on_about_ok_click), ],
            actions_alignment=MainAxisAlignment.END,
        )

        # 添加笔记本
        self.tf_notebook = TextField(hint_text='请输入笔记本名称')
        self.text_parent_name = Text('初始目录')
        self.dlg_add_notebook = AlertDialog(
            modal=True,
            title=Text('添加笔记本'),
            content=Column(
                controls=[
                    self.text_parent_name,
                    self.tf_notebook,
                ],
                width=300,
                height=90,
            ),
            actions=[
                TextButton("确定", on_click=self.on_dlg_add_notebook_ok_click),
                TextButton("取消", on_click=self.on_dlg_add_notebook_cancel_click)
            ],
            actions_alignment=MainAxisAlignment.END,
            # on_dismiss=lambda e: print("Modal dialog dismissed!"),
        )

        self.drawer = NavigationDrawer(
            position=NavigationDrawerPosition.START,
            controls=[Container(
                content=self.build_drawer(),
                expand=1,
                padding=0,
                margin=0,
            )]
        )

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
                # height=70,
                selected_index=1,
                on_change=self.on_navigation_bar_change
            ),
            content=content,
            drawer=self.drawer,
            width=self.page.width,
            height=self.page.height,
            expand=True,
            adaptive=True,
        )
        self.controls = [pagelet, self.dlg_about, self.dlg_add_notebook]

    def on_navigation_bar_change(self, event):
        match event.control.selected_index:
            case 0:
                self.page.go('/main_view')
            case 1:
                self.page.go('/notebook_view')

    def on_menu_click(self, e):
        self.drawer.open = True
        e.control.page.update()

    def on_about_click(self, e):
        self.page.dialog = self.dlg_about
        self.dlg_about.open = True
        self.page.update()

    def on_about_ok_click(self, e):
        self.dlg_about.open = False
        self.page.update()

    def on_dlg_add_notebook_ok_click(self, e):
        notebook_name = self.tf_notebook.value
        resp = APIRequest.add_notebook(
            self.page.client_storage.get('token'),
            self.page.client_storage.get('user_id'),
            notebook_name,
            self.parent_notebook_id
        )
        if resp:
            self.dlg_add_notebook.open = False
            self.page.update()
            return
        else:
            snack_bar = SnackBar(Text("添加笔记本失败!"))
            e.control.page.overlay.append(snack_bar)
            snack_bar.open = True
            e.control.page.update()

    def on_dlg_add_notebook_cancel_click(self, e):
        self.dlg_add_notebook.open = False
        self.page.update()

    def on_logout(self, e):
        req_result = APIRequest.logout(self.page.client_storage.get('token'))
        if req_result is True:
            self.page.go('/login')
            return
        snack_bar = SnackBar(Text("用户退出登录请求失败!"))
        e.control.page.overlay.append(snack_bar)
        snack_bar.open = True
        e.control.page.update()

    def open_drawer(self, e):
        if self.page:
            if self.drawer not in self.page.controls:
                pass
            self.drawer.open = True
            self.page.update()

    # def did_mount(self):
    #     self.page.drawer = self.drawer

    def on_notebook_parent_list_click(self, e):
        notebook_info = e.control.data
        self.parent_notebook_id = notebook_info.get('id')
        self.parent_notebook_name = notebook_info.get('name')

    def on_notebook_list_click(self, e):
        notebook_info = e.control.data
        notebook_id = notebook_info.get('id')
        self.page.go(f'/list?id={notebook_id}')

    def on_add_notebook(self, e):
        parent_notebook_name = self.parent_notebook_name if self.parent_notebook_name else '无'
        self.text_parent_name.value = f'父目录:{parent_notebook_name}'
        self.dlg_add_notebook.open = True
        self.page.update()

    def add_sub_notebook(self, item_data, parent_node):
        note_children = item_data.get('notebook_children')
        for node in note_children:
            if node.get('notebook_children'):
                tile = ExpansionTile(
                    title=Text(node.get('name')),
                    leading=Icon(name=Icons.FOLDER, color=Colors.YELLOW_800),
                    affinity=TileAffinity.PLATFORM,
                    maintain_state=True,
                    collapsed_text_color=Colors.BLACK,
                    text_color=Colors.BLACK,
                    trailing=Icon(Icons.ARROW_DROP_DOWN),
                    data=node,
                    on_change=self.on_notebook_parent_list_click,
                )
                parent_node.controls.append(tile)
                self.add_sub_notebook(node, tile)
            else:
                list_tile = ListTile(
                    title=Text(node.get('name')),
                    leading=Icon(name=Icons.FOLDER_SHARP, color=Colors.YELLOW_800),
                    data=node,
                    on_click=self.on_notebook_list_click,
                )
                parent_node.controls.append(list_tile)

    def build_notebooks_list(self):
        notebooks_list = APIRequest.query_notebooks(
            self.page.client_storage.get('token'),
            self.page.client_storage.get('user_id')
        )
        if not notebooks_list:
            return
        tiles = []
        cols = Column(
            adaptive=True,
            # auto_scroll=True,
            scroll=ScrollMode.AUTO,
            width=self.page.width,
            height=self.page.height - 140,
        )
        for item in notebooks_list:
            if item.get('parent') is not None:
                continue
            tile = ExpansionTile(
                title=Text(item.get('name')),
                leading=Icon(name=Icons.FOLDER, color=Colors.YELLOW_800),
                affinity=TileAffinity.PLATFORM,
                maintain_state=True,
                collapsed_text_color=Colors.BLACK,
                text_color=Colors.BLACK,
                trailing=Icon(Icons.ARROW_DROP_DOWN),
                data = item,
                on_change=self.on_notebook_parent_list_click,
            )
            tiles.append(tile)
            self.add_sub_notebook(item, tile)
        cols.controls = tiles
        return cols

    def build_drawer(self):
        user_info = APIRequest.query_user_info(self.page.client_storage.get('token'))
        avatar_url = user_info.get('avatar_url', f'/icons/head.png')
        text_user = Text(
            user_info.get('nick_name', '用户名'),
            size=14,
            color=Colors.WHITE
        )
        img_avatar = Image(src=avatar_url,
                           width=32,
                           height=32,
                           fit=ImageFit.CONTAIN,
                           border_radius=border_radius.all(30)
        )
        head = Container(
            content=Row(
                controls=[img_avatar,
                          text_user],
                alignment=MainAxisAlignment.SPACE_AROUND,
                # vertical_alignment=CrossAxisAlignment.CENTER,
                # spacing=10
            ),
            bgcolor=Colors.BLUE_600,
            adaptive=True,
        )
        col_drawer = Column(
            controls=[
                head,
                # ListTile(title=Text('近期笔记'),
                #          selected=self.selected_idx == 0,
                #          selected_tile_color=Colors.BLUE_100,
                #          hover_color=Colors.BLUE_50,
                #          leading=Icon(Icons.TIMELINE),
                #          on_click=self.on_recent_note_click,
                # ),
                # ListTile(title=Text('收藏笔记'),
                #          selected=self.selected_idx == 1,
                #          leading=Icon(Icons.STAR),
                #          selected_tile_color=Colors.BLUE_100,
                #          hover_color=Colors.BLUE_50,
                #          on_click=self.on_favorites_note_click,
                # ),
                # ListTile(title=Text('回收箱'),
                #          selected=self.selected_idx == 2,
                #          leading=Icon(Icons.DELETE),
                #          selected_tile_color=Colors.BLUE_100,
                #          hover_color=Colors.BLUE_50,
                #          data = 2,
                #          on_click=self.on_trash_note_click,
                # ),
                Container(expand=True),
                Divider(
                    thickness=1,
                    color=Colors.GREY_200
                ),
                ListTile(title=Text('关于我们'),
                         leading=Icon(Icons.HELP),
                         on_click=self.on_about_click,
                ),
                ListTile(title=Text('退出登录'),
                         leading=Icon(Icons.EXIT_TO_APP),
                         on_click=self.on_logout,
                ),
            ],
            # alignment=MainAxisAlignment.START,
        )
        return col_drawer

    def build_interface(self):
        # 标题栏
        title_bar = Container(
            content=Row(
                controls=[
                    IconButton(icon=Icons.MENU,
                               icon_color=Colors.WHITE,
                               on_click=self.on_menu_click
                    ),
                    Text('笔记本',
                         size=20,
                         weight=FontWeight.BOLD,
                         color=Colors.WHITE
                    ),
                    Container(expand=True),
                    # IconButton(icon=Icons.REFRESH, icon_color=Colors.WHITE),
                    IconButton(icon=Icons.ADD,
                               icon_color=Colors.WHITE,
                               on_click=self.on_add_notebook),
                ]
            ),
            height=45,
            border_radius=3,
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
            # auto_scroll=True,
            # scroll=ScrollMode.AUTO,
            width=self.page.width,
            spacing=0,
            tight=True,
        )
        return col_notes
