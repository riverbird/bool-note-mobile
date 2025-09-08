# coding:utf-8
import json
from datetime import datetime

import httpx
from flet import Column, Row, Icons, Colors
from flet.core import border, border_radius, alignment, padding
from flet.core.alert_dialog import AlertDialog
from flet.core.app_bar import AppBar
from flet.core.border import BorderSide, BorderSideStrokeAlign
from flet.core.container import Container
from flet.core.control_event import ControlEvent
from flet.core.dismissible import Dismissible
from flet.core.divider import Divider
from flet.core.floating_action_button import FloatingActionButton
from flet.core.icon import Icon
from flet.core.icon_button import IconButton
from flet.core.image import Image
from flet.core.list_tile import ListTile
from flet.core.list_view import ListView
from flet.core.navigation_bar import NavigationBar, NavigationBarDestination
from flet.core.navigation_drawer import NavigationDrawer, NavigationDrawerPosition
from flet.core.progress_bar import ProgressBar
from flet.core.progress_ring import ProgressRing
from flet.core.safe_area import SafeArea
from flet.core.snack_bar import SnackBar, DismissDirection
from flet.core.text import Text
from flet.core.text_button import TextButton
from flet.core.types import MainAxisAlignment, CrossAxisAlignment, ImageFit, FontWeight

from note_type import NoteType


class MainView(Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.selected_idx = -1

        self.alignment = MainAxisAlignment.SPACE_BETWEEN,
        self.spacing = 0
        self.tight = True

        self.dlg_about = AlertDialog(
            modal=True,
            title=Text('关于'),
            content=Column(
                controls=[Divider(height=1, color='gray'),
                          Text('布尔笔记v0.2.0'),
                          Text('浙江舒博特网络科技有限公司 出品'),
                          Text('官网: http://https://www.zjsbt.cn/service/derivatives'),
                          ],
                alignment=MainAxisAlignment.START,
                width=300,
                height=90,
            ),
            actions=[TextButton("确定", on_click=self.on_about_ok_click), ],
            actions_alignment=MainAxisAlignment.END,
        )

        # 抽屉
        self.page.run_task(self.build_drawer)
        # self.drawer = NavigationDrawer(
        #     position=NavigationDrawerPosition.START,
        #     controls=[
        #         Container(
        #             content=self.build_drawer(),
        #             expand=1,
        #             padding=0,
        #             margin=0,
        #         )
        #     ]
        # )

        self.page.floating_action_button = FloatingActionButton(
            icon=Icons.ADD,
            bgcolor=Colors.BLUE,
            foreground_color=Colors.WHITE,
            data=0,
            on_click=self.on_fab_pressed,
        )

        self.page.appbar = AppBar(
            title=Text('布尔笔记', color=Colors.WHITE),
            bgcolor=Colors.BLUE,
            color=Colors.WHITE,
            actions=[
                IconButton(
                    icon=Icons.SEARCH,
                    on_click=self.on_search_note,
                ),
                IconButton(
                    icon=Icons.REFRESH,
                    on_click=self.on_button_refresh_click
                ),
            ],
        )

        self.page.navigation_bar = NavigationBar(
            destinations=[
                NavigationBarDestination(
                    icon=Icons.NOTES_OUTLINED,
                    selected_icon=Icons.NOTES,
                    label="近期笔记",
                    adaptive=True
                ),
                NavigationBarDestination(
                    icon=Icons.CATEGORY_OUTLINED,
                    selected_icon=Icons.CATEGORY,
                    label="笔记本",
                    adaptive=True
                ),
            ],
            # height=70,
            selected_index=0,
            on_change=self.on_navigation_bar_change
        )

        content = self.build_interface()
        self.controls = [content, self.dlg_about]
        self.page.run_task(self.query_note_list)

    def on_navigation_bar_change(self, event):
        match event.control.selected_index:
            case 0:
                # self.page.go('/main_view')
                pass
            case 1:
                # self.page.go('/notebook_view')
                self.page.controls.clear()
                from notebook_view import NotebookView
                page_view = SafeArea(
                    NotebookView(self.page),
                    adaptive=True,
                    expand=True
                )
                self.page.controls.append(page_view)
                self.page.update()

    async def query_note_list(self, flag='recent', read_cache=True):
        self.progress_bar.visible = True
        self.page.update()
        self.note_list.controls.clear()

        # 读取本地绘存
        if read_cache and flag == 'recent':
            cached_note_list_value = await self.page.client_storage.get_async('default_note_list')
            cached_note_list = json.loads(cached_note_list_value) if cached_note_list_value else []
            if cached_note_list:
                self.__handle_note_list(cached_note_list)
                self.progress_bar.visible = False
                self.page.update()
                return

        # 请求远程数据
        token = await self.page.client_storage.get_async('token')
        user_id = await self.page.client_storage.get_async('user_id')
        headers = {"Authorization": f'Bearer {token}'}
        match flag:
            case 'favorites':
                url = f'https://restapi.10qu.com.cn/note/?user={user_id}&favorite=true&delete_flag=false&ordering=-update_time'
            case 'trash':
                url = f'https://restapi.10qu.com.cn/note/?user={user_id}&delete_flag=true&ordering=-update_time'
            case _:
                url = f'https://restapi.10qu.com.cn/note/?user={user_id}&delete_flag=false&ordering=-update_time'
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
            self.__handle_note_list(notes)
            # 将数据写入缓存
            if flag == 'recent':
                cached_note_list_str = json.dumps(notes)
                await self.page.client_storage.set_async('default_note_list', cached_note_list_str)
        except httpx.HTTPError as e:
            snack_bar = SnackBar(Text(f"查询笔记列表请求失败，请刷新重试。{str(e)}"))
            self.page.overlay.append(snack_bar)
            snack_bar.open = True
        self.progress_bar.visible = False
        self.page.update()

    async def __handle_note_delete(self, _id, notes):
        note_list = notes.copy()
        idx = next((i for i, x in enumerate(note_list) if x['id'] == _id), None)
        if idx is not None:
            removed = notes.pop(idx)
            if self.selected_idx == 2:
                await self.delete_note(removed)
            else:
                await self.make_note_delete_flag(removed)
            lst_flag = ['recent', 'favorites', 'trash']
            await self.query_note_list(lst_flag[self.selected_idx], False)
            snack_bar = SnackBar(Text(f'已删除:{removed["title"]}'))
            self.page.overlay.append(snack_bar)
            snack_bar.open = True
            self.page.update()

    def __handle_note_list(self, notes:list):
        lst_note_type = [
            '文本笔记', '代码笔记', 'Markdown笔记',
            '备忘笔记', '富文本笔记', '表格笔记',
            '大纲笔记', '绘画笔记', '图表笔记',
            'PDF笔记', '时间轴笔记'
        ]

        def on_item_dismiss(e: ControlEvent, _id: int):
            self.page.run_task(self.__handle_note_delete, _id, notes)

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
                             size=12,
                             color=Colors.BLUE_600),
                    ],
                ),
                data=note,
                adaptive=True,
                border_radius=2,
                on_click=self.on_note_item_click,
                border=border.only(None, None, None,
                                   BorderSide(1, Colors.GREY_200, BorderSideStrokeAlign.INSIDE))
            )
            dis_note_item = Dismissible(
                key = str(note.get('id')),
                content = note_item,
                dismiss_direction=DismissDirection.END_TO_START,
                secondary_background=Container(
                    bgcolor=Colors.RED_500,
                    alignment=alignment.center_right,
                    padding=padding.only(right=16),
                    content=Row(
                        controls=[
                            Icon(Icons.DELETE_FOREVER),
                            Text(
                                '删除',
                                weight=FontWeight.BOLD,
                                color=Colors.WHITE,
                            ),
                        ],
                        spacing=8
                    ),
                ),
                on_dismiss=lambda e, _id=note['id']: on_item_dismiss(e, _id),
                dismiss_thresholds={
                    DismissDirection.END_TO_START: 0.2,
                    DismissDirection.START_TO_END: 0.2,
                }
            )
            self.note_list.controls.append(dis_note_item)
        self.note_list.update()

    async def make_note_delete_flag(self, note_info):
        # orig_delete_flag = note_info.get('delete_flag')
        # dest_delete_flag = not orig_delete_flag
        dest_delete_flag = True
        token = await self.page.client_storage.get_async('token')
        headers = {"Authorization": f'Bearer {token}'}
        user_input = {'delete_flag': dest_delete_flag}
        note_id = note_info.get('id')
        url = f'https://restapi.10qu.com.cn/note_detail/{note_id}/'
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                resp = await client.patch(
                    url,
                    headers=headers,
                    json=user_input,
                )
                resp.raise_for_status()
                if resp.status_code != 200:
                    snack_bar = SnackBar(Text(f"修改笔记删除状态失败."))
                    self.page.overlay.append(snack_bar)
                    snack_bar.open = True
                    self.page.update()
                    return
                update_result = resp.json()
        except httpx.HTTPError as ex:
            snack_bar = SnackBar(Text(f"修改笔记删除状态失败:{str(ex)}"))
            self.page.overlay.append(snack_bar)
            snack_bar.open = True
            self.page.update()
            return
        update_result_text = '成功' if update_result else '失败'
        snack_bar = SnackBar(Text(f"修改笔记删除状态{update_result_text}!"))
        self.page.overlay.append(snack_bar)
        snack_bar.open = True
        self.page.update()

    async def delete_note(self, note_info):
        token = await self.page.client_storage.get_async('token')
        headers = {"Authorization": f'Bearer {token}'}
        note_id = note_info.get('id')
        url = f'https://restapi.10qu.com.cn/note_detail/{note_id}/'
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                resp = await client.delete(
                    url,
                    headers=headers,
                )
                resp.raise_for_status()
                if resp.status_code != 204:
                    snack_bar = SnackBar(Text(f"删除笔记失败."))
                    self.page.overlay.append(snack_bar)
                    snack_bar.open = True
                    self.page.update()
                    return
                update_result = resp.status_code == 204
        except httpx.HTTPError as ex:
            snack_bar = SnackBar(Text(f"删除笔记失败:{str(ex)}"))
            self.page.overlay.append(snack_bar)
            snack_bar.open = True
            self.page.update()
            return
        update_result_text = '成功' if update_result else '失败'
        snack_bar = SnackBar(Text(f"删除笔记:{update_result_text}!"))
        self.page.overlay.append(snack_bar)
        snack_bar.open = True
        self.page.update()

    def on_fab_pressed(self, e):
        # self.page.go('/edit?id=null')
        self.page.controls.clear()
        from note_editor import NoteEditorView
        page_view = SafeArea(
            NoteEditorView(self.page, None, None),
            adaptive=True,
            expand=True
        )
        self.page.controls.append(page_view)
        self.page.update()

    async def on_button_refresh_click(self, e):
        lst_flag = ['recent', 'favorites', 'trash']
        str_flag = lst_flag[self.selected_idx]
        await self.query_note_list(flag=str_flag, read_cache=False)

    def on_note_item_click(self, e):
        note_data = e.control.data
        # note_id = note_data.get('id')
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

    # def on_menu_click(self, e):
    #     self.drawer.open = True
    #     e.control.page.update()

    def on_about_click(self, e):
        self.page.dialog = self.dlg_about
        self.dlg_about.open = True
        self.page.update()

    def on_about_ok_click(self, e):
        self.dlg_about.open = False
        self.page.update()

    async def on_logout(self, e):
        url = 'https://restapi.10qu.com.cn/logout/'
        token = await self.page.client_storage.get_async('token')
        headers = {"Authorization": f'Bearer {token}'}
        progress_ring = ProgressRing(width=32, height=32, stroke_width=2)
        progress_ring.top = self.page.height / 2 - progress_ring.height / 2
        progress_ring.left = self.page.width / 2 - progress_ring.width / 2
        e.control.page.overlay.append(progress_ring)
        e.control.page.update()
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                resp = await client.get(
                    url,
                    headers=headers,
                )
                resp.raise_for_status()
                if resp.status_code != 200:
                    snack_bar = SnackBar(Text("退出登录失败，请稍后重新再试。"))
                    e.control.page.overlay.append(snack_bar)
                    snack_bar.open = True
                    progress_ring.visible = False
                    e.control.page.update()
                    return
                data = resp.json()
                if data.get('code') != '0':
                    snack_bar = SnackBar(Text("退出登录失败，请稍后重新再试。"))
                    e.control.page.overlay.append(snack_bar)
                    snack_bar.open = True
                    progress_ring.visible = False
                    e.control.page.update()
                    return
        except httpx.HTTPError as ex:
            snack_bar = SnackBar(Text(f"退出登录失败:{str(ex)}"))
            e.control.page.overlay.append(snack_bar)
            snack_bar.open = True
            progress_ring.visible = False
            e.control.page.update()
        progress_ring.visible = False
        # 跳转至登录界面
        await self.page.client_storage.clear_async()
        from login import LoginControl
        page_view = SafeArea(
            LoginControl(self.page),
            adaptive=True,
            expand=True
        )
        self.page.controls.clear()
        self.page.controls.append(page_view)
        self.page.update()

    async def on_recent_note_click(self, e):
        await self.query_note_list(flag='recent')
        self.selected_idx = 0
        self.page.appbar.title.value = '近期笔记'
        self.page.drawer.open = False
        self.page.update()

    async def on_favorites_note_click(self, e):
        await self.query_note_list(flag='favorites')
        self.selected_idx = 1
        self.page.appbar.title.value = '收藏笔记'
        self.page.drawer.open = False
        self.page.update()

    async def on_trash_note_click(self, e):
        await self.query_note_list(flag='trash')
        self.selected_idx = 2
        self.page.appbar.title.value = '回收箱'
        self.page.drawer.open = False
        self.page.update()

    def on_search_note(self, e):
        # self.page.go('/query')
        self.page.controls.clear()
        from search_note import SearchNoteView
        page_view = SafeArea(
            SearchNoteView(self.page),
            adaptive=True,
            expand=True
        )
        self.page.controls.append(page_view)
        self.page.update()

    async def build_drawer(self):
        cached_user_info_value = await self.page.client_storage.get_async('note_user_info')
        cached_user_info = json.loads(cached_user_info_value) if cached_user_info_value else {}
        if cached_user_info:
            avatar_url = cached_user_info.get('avatar_url', 'assets/default_avatar.png')
            nick_name = cached_user_info.get('nick_name', '用户名')
        else:
            token = await self.page.client_storage.get_async('token')
            url = 'https://restapi.10qu.com.cn/user_info/'
            headers = {'Authorization': f'Bearer {token}'}
            try:
                async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                    resp = await client.get(
                        url,
                        headers=headers,
                    )
                    resp.raise_for_status()
                    if resp.status_code != 200:
                        snack_bar = SnackBar(Text("获取用户信息失败."))
                        self.page.overlay.append(snack_bar)
                        snack_bar.open = True
                        avatar_url = 'assets/default_avatar.png'
                        nick_name = '未知'
                        self.page.update()
                    else:
                        data = resp.json()
                        user_info = data.get('results')
                        avatar_url = user_info.get('avatar_url', 'assets/default_avatar.png')
                        nick_name = user_info.get('nick_name', '')
                        cached_user_info_str = json.dumps(user_info)
                        await self.page.client_storage.set_async('note_user_info', cached_user_info_str)
            except httpx.HTTPError as ex:
                snack_bar = SnackBar(Text(f"获取用户信息失败：{str(ex)}"))
                self.page.overlay.append(snack_bar)
                snack_bar.open = True
                avatar_url = 'assets/default_avatar.png'
                nick_name = '未知'
                self.page.update()

        text_user = Text(
            nick_name,
            size=14,
            color=Colors.WHITE
        )
        img_avatar = Image(
            src=avatar_url,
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
            height=100,
            alignment=alignment.center_left,
            adaptive=True,
        )
        col_drawer = Column(
            controls=[
                head,
                ListTile(title=Text('近期笔记'),
                         selected=self.selected_idx == 0,
                         selected_tile_color=Colors.BLUE_100,
                         hover_color=Colors.BLUE_50,
                         leading=Icon(Icons.TIMELINE),
                         on_click=self.on_recent_note_click,
                ),
                ListTile(title=Text('收藏笔记'),
                         selected=self.selected_idx == 1,
                         leading=Icon(Icons.STAR),
                         selected_tile_color=Colors.BLUE_100,
                         hover_color=Colors.BLUE_50,
                         on_click=self.on_favorites_note_click,
                ),
                ListTile(title=Text('回收箱'),
                         selected=self.selected_idx == 2,
                         leading=Icon(Icons.DELETE),
                         selected_tile_color=Colors.BLUE_100,
                         hover_color=Colors.BLUE_50,
                         data = 2,
                         on_click=self.on_trash_note_click,
                ),
                Container(expand=True),
                Divider(
                    thickness=1,
                    color=Colors.GREY_200,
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
        # return col_drawer
        self.page.drawer = NavigationDrawer(
            position=NavigationDrawerPosition.START,
            open=False,
            controls=[
                Container(
                    content=col_drawer,
                    expand=1,
                    padding=0,
                    margin=0,
                )
            ]
        )
        self.page.update()

    def build_interface(self):
        # 笔记列表
        self.note_list = ListView(
            spacing=10,
            padding=padding.only(left=2, top=5, right=2, bottom=5),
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
                self.note_list,
                self.progress_bar,
            ],
            alignment=MainAxisAlignment.START,
            horizontal_alignment=CrossAxisAlignment.START,
            adaptive=True,
            width=self.page.width,
            spacing=0,
            tight=True,
        )
        return col_notes
