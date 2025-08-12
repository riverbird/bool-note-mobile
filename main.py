# coding:utf-8
# import os
from urllib.parse import urlparse, parse_qs

import flet
from flet import Page, Theme
from flet.core import margin, padding
from flet.core.safe_area import SafeArea
from flet.core.theme import DatePickerTheme
from flet.core.types import VisualDensity, MainAxisAlignment, CrossAxisAlignment, ThemeMode, PagePlatform, ScrollMode, \
    Locale
from flet.core.view import View

from api_request import APIRequest
from login import LoginControl
from main_view import MainView
from note_detail import NoteDetailView
from note_editor import NoteEditorView
from notebook_view import NotebookView
from notelist_view import NoteListView
from search_note import SearchNoteView
from search_result_view import SearchResultView


def login_interface(page: Page):
    return SafeArea(
        LoginControl(page),
        maintain_bottom_view_padding=True,
        adaptive=True,
        expand=True
    )

def main_view_interface(page: Page):
    # return SafeArea(
    #     MainView(page),
    #     maintain_bottom_view_padding=True,
    #     adaptive=True,
    #     # bottom=True,
    #     expand=True
    # )
    return MainView(page)

def notebook_view_interface(page: Page):
    # return SafeArea(
    #     NotebookView(page),
    #     maintain_bottom_view_padding=True,
    #     expand=True
    # )
    return NotebookView(page)

def note_detail_view_interface(page: Page, note_id):
    return SafeArea(
        NoteDetailView(page, note_id),
        maintain_bottom_view_padding=True,
        adaptive=True,
        expand=True
    )

def note_editor_interface(page: Page, note_id):
    return SafeArea(
        NoteEditorView(page, note_id),
        maintain_bottom_view_padding=True,
        adaptive=True,
        expand=True
    )

def notelist_view_interface(page: Page, notebook_id):
    return SafeArea(
        NoteListView(page, notebook_id),
        maintain_bottom_view_padding=True,
        expand=True
    )

def search_note_view_interface(page: Page):
    return SafeArea(
        SearchNoteView(page),
        maintain_bottom_view_padding=True,
        expand=True
    )

def search_result_view_interface(page: Page, str_keyword):
    return SafeArea(
        SearchResultView(page, str_keyword),
        maintain_bottom_view_padding=True,
        expand=True
    )

def main(page: Page):
    # 让 requests / httpx / urllib3 使用我们自带的证书
    # certifi_path = os.path.join(os.path.dirname(__file__), "assets", "cacert.pem")
    # os.environ["SSL_CERT_FILE"] = certifi_path
    # os.environ["REQUESTS_CA_BUNDLE"] = certifi_path  # 如果用 requests

    # 页面属性
    page.title = '布尔笔记'
    page.window.icon = '/icons/app_icon.png'
    page.adaptive = True
    page.scroll = ScrollMode.ADAPTIVE
    # page.padding=padding.only(bottom=28)
    page.margin=margin.all(0)
    page.padding=padding.all(0),
    page.platform=PagePlatform.ANDROID
    page.vertical_alignment = MainAxisAlignment.CENTER
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    page.theme_mode = ThemeMode.SYSTEM
    page.theme = Theme(
        color_scheme_seed="blue",
        font_family='微软雅黑',
        date_picker_theme=DatePickerTheme(locale=Locale('zh', 'CN')),
        visual_density=VisualDensity.ADAPTIVE_PLATFORM_DENSITY,
        use_material3=False)
    page.dark_theme = Theme(
        color_scheme_seed="green",
        font_family='微软雅黑',
        date_picker_theme=DatePickerTheme(locale=Locale('zh', 'CN')),
        visual_density=VisualDensity.ADAPTIVE_PLATFORM_DENSITY,
        use_material3=False)

    # 路由处理
    def route_change(e):
        page.views.clear()
        match e.route:
            case '/':
                page.views.append(View('/',
                                       [login_interface(page)]))
            case '/login':
                page.views.append(View('/login',
                                       [login_interface(page)]))
            case '/main_view':
                page.views.append(View('/main_view',
                                       [main_view_interface(page)]))
            case '/notebook_view':
                page.views.append(View('/notebook_view',
                                       [notebook_view_interface(page)]))
            case '/query':
                page.views.append(
                    View(
                        '/query',
                              [search_note_view_interface(page)]
                    )
                )

        if e.route.startswith('/view'):
            parsed_url = urlparse(e.route)
            query_params = parse_qs(parsed_url.query)
            note_id = query_params.get('id', [None])[0]
            note_id = int(note_id)
            page.views.append(View(e.route,
                                   [note_detail_view_interface(page, note_id)],
                                   adaptive=True))
        elif e.route.startswith('/edit'):
            parsed_url = urlparse(e.route)
            query_params = parse_qs(parsed_url.query)
            note_id = query_params.get('id', [None])[0]
            if note_id == 'null':
                note_id = None
            else:
                note_id = int(note_id)
            page.views.append(View(e.route,
                                   [note_editor_interface(page, note_id)],
                                   adaptive=True))
        elif e.route.startswith('/list'):
            parsed_url = urlparse(e.route)
            query_params = parse_qs(parsed_url.query)
            note_id = query_params.get('id', [None])[0]
            note_id = int(note_id)
            page.views.append(View(e.route,
                                   [notelist_view_interface(page, note_id)],
                                   adaptive=True))
        elif e.route.startswith('/search'):
            parsed_url = urlparse(e.route)
            query_params = parse_qs(parsed_url.query)
            str_keyword = query_params.get('text', [None])[0]
            page.views.append(View(e.route,
                                   [search_result_view_interface(page, str_keyword)],
                                   adaptive=True))
        page.update()

    page.on_route_change = route_change

    # 初始页面
    token = page.client_storage.get('token')
    if token is not None:
        token = token.strip('"')
        dct_ret = APIRequest.query_user_info(token)
        if dct_ret is not None:
            page.go('/main_view')
        else:
            page.go('/login')
    else:
        page.go('/')

    page.window.center()


flet.app(
    target=main,
    assets_dir='assets',
    view=flet.AppView.WEB_BROWSER)
