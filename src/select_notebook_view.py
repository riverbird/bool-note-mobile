# coding:utf-8
from flet import Column, Icon, Icons, Colors
from flet.core.expansion_tile import ExpansionTile, TileAffinity
from flet.core.list_tile import ListTile
from flet.core.text import Text
from flet.core.types import MainAxisAlignment, CrossAxisAlignment, ScrollMode

from api_request import APIRequest

class SelectNotebookView(Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.parent_notebook_id = None
        self.controls = [self.build_interface()]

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

    def build_notebooks_list(self):
        notebooks_list = APIRequest.query_notebooks(
            self.page.client_storage.get('token'),
            self.page.client_storage.get('user_id')
        )
        if not notebooks_list:
            return []
        tiles = []
        cols = Column(
            adaptive=True,
            auto_scroll=True,
            scroll=ScrollMode.AUTO,
            width=self.page.width,
            height=self.page.height - 150,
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

    def build_interface(self):
        # 笔记本列表
        self.notebooks_list = self.build_notebooks_list()
        col_notes = Column(
            controls = [
                self.notebooks_list,
            ],
            alignment=MainAxisAlignment.START,
            horizontal_alignment=CrossAxisAlignment.START,
            adaptive=True,
            # auto_scroll=True,
            # scroll=ScrollMode.AUTO,
            width=self.page.width,
        )
        return col_notes
