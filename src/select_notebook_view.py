# coding:utf-8
import json

import httpx
from flet import Column, Icon, Icons, Colors
from flet.core.expansion_tile import ExpansionTile, TileAffinity
from flet.core.list_tile import ListTile
from flet.core.snack_bar import SnackBar
from flet.core.text import Text
from flet.core.types import MainAxisAlignment, CrossAxisAlignment, ScrollMode

class SelectNotebookView(Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.parent_notebook_id = None
        # self.controls = [self.build_interface()]
        self.page.run_task(self.build_interface)

    def on_notebook_parent_list_click(self, e):
        notebook_info = e.control.data
        self.parent_notebook_id = notebook_info.get('id')
        self.data = {
            "id": notebook_info.get('id'),
            "name": notebook_info.get('name')
        }

    def on_notebook_list_click(self, e):
        notebook_info = e.control.data
        self.data = {
            "id": notebook_info.get('id'),
            "name": notebook_info.get('name')
        }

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

    async def build_notebooks_list(self):
        # notebooks_list = APIRequest.query_notebooks(
        #     self.page.client_storage.get('token'),
        #     self.page.client_storage.get('user_id')
        # )
        notebook_list = await self.__query_notebooks()
        if not notebook_list:
            return []
        tiles = []
        cols = Column(
            adaptive=True,
            scroll=ScrollMode.AUTO,
            width=self.page.width,
            height=self.page.height - 150,
        )
        for item in notebook_list:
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

    async def build_interface(self):
        # 笔记本列表
        self.notebooks_list = await self.build_notebooks_list()
        col_notes = Column(
            controls = [
                self.notebooks_list,
            ],
            alignment=MainAxisAlignment.START,
            horizontal_alignment=CrossAxisAlignment.START,
            adaptive=True,
            # scroll=ScrollMode.AUTO,
            width=self.page.width,
        )
        # return col_notes
        self.controls = [col_notes]
        self.page.update()
