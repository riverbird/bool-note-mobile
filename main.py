# coding:utf-8
from urllib.parse import urlparse, parse_qs

import flet
from flet import Page, Theme
from flet.core.safe_area import SafeArea
from flet.core.theme import DatePickerTheme
from flet.core.types import VisualDensity, MainAxisAlignment, CrossAxisAlignment, ThemeMode, PagePlatform, ScrollMode, \
    Locale
from flet.core.view import View

from api_request import APIRequest
from login import LoginControl
from main_view import MainView
from note_detail import NoteDetailView
from notebook_view import NotebookView


def login_interface(page: Page):
    return SafeArea(LoginControl(page),
                    maintain_bottom_view_padding=True,
                    expand=True)

def main_view_interface(page: Page):
    return SafeArea(MainView(page),
                    maintain_bottom_view_padding=True,
                    expand=True)

def notebook_view_interface(page: Page):
    return SafeArea(NotebookView(page),
                    maintain_bottom_view_padding=True,
                    expand=True)

def note_detail_view_interface(page: Page, note_id):
    return SafeArea(NoteDetailView(page, note_id),
                    maintain_bottom_view_padding=True,
                    expand=True)
#
# def tasklist_interface(page: Page, list_id):
#     return SafeArea(
#         TaskListControl(page, list_id),
#         bottom=True,
#         expand=True)

def main(page: Page):
    # 页面属性
    page.adaptive = True
    page.title = '布尔笔记'
    page.window.icon = '/icons/app_icon.png'
    # page.bgcolor = Colors.WHITE
    page.scroll = ScrollMode.ADAPTIVE
    # page.padding=padding.only(bottom=28)
    # page.margin=margin.all(0)
    page.platform=PagePlatform.ANDROID
    page.vertical_alignment = MainAxisAlignment.CENTER
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    # page.appbar = AppBar(title=Text("主页"), bgcolor=Colors.BLUE_GREY_100)
    page.theme_mode = ThemeMode.SYSTEM
    page.theme = Theme(
        color_scheme_seed="blue",
        font_family='微软雅黑',
        date_picker_theme=DatePickerTheme(locale=Locale('zh', 'CN')),
        visual_density=VisualDensity.ADAPTIVE_PLATFORM_DENSITY,
        use_material3=True)
    page.dark_theme = Theme(
        color_scheme_seed="green",
        font_family='微软雅黑',
        date_picker_theme=DatePickerTheme(locale=Locale('zh', 'CN')),
        visual_density=VisualDensity.ADAPTIVE_PLATFORM_DENSITY,
        use_material3=True)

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

        if e.route.startswith('/tasklist'):
            parsed_url = urlparse(e.route)
            query_params = parse_qs(parsed_url.query)
            note_id = query_params.get('id', [None])[0]
            if note_id not in ['today', 'all', 'future', 'expired']:
                list_id = int(note_id)
            page.views.append(View(e.route,
                                   [note_detail_view_interface(page, note_id)],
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
