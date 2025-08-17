import requests
import json
from note_type import NoteType

SHIQU_SERVICE_AUTH_TYPE = 'Bearer'
SHIQU_SERVICE_BASE_URL = 'https://restapi.10qu.com.cn'

class APIRequest(object):

    @staticmethod
    def login_by_password(username, password):
        user_input = {'username': username,
                      'password': password}
        req = requests.post(
            url='https://restapi.10qu.com.cn/username_login/',
            data=user_input
        )
        return req

    @staticmethod
    def send_sms(phone_num):
        user_input = {'mobile': phone_num}
        req = requests.post(
            url='https://restapi.10qu.com.cn/sms_code/',
            data=user_input
        )
        return req

    @staticmethod
    def login_by_code(phone_num, sms_code):
        user_input = {'mobile': phone_num,
                      'sms_code': sms_code}
        req = requests.post(
            url='https://restapi.10qu.com.cn/mobile_login/',
            data=user_input
        )
        json_req = json.loads(req.text)
        return json_req

    @staticmethod
    def logout(token):
        headers = {'Authorization': f'Bearer {token}'}
        req = requests.get(
            url=f'https://restapi.10qu.com.cn/logout/',
            headers=headers
        )
        json_req = json.loads(req.text)
        return json_req.get('code') == '0'

    @staticmethod
    def registry(username, password):
        user_input = {'custom_username': username,
                      'password': password}
        req = requests.post(
            url='https://restapi.10qu.com.cn/username_register/',
            data=user_input
        )
        json_req = json.loads(req.text)
        return json_req

    @staticmethod
    def query_user_info(token):
        headers = {'Authorization': f'Bearer {token}'}
        req = requests.get(
            url='https://restapi.10qu.com.cn/user_info/',
            headers=headers
        )
        json_req = json.loads(req.text)
        dct_ret = json_req.get('results')
        return dct_ret

    @staticmethod
    def query_notes(token, user_id):
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        req = requests.get(
            url=f'{SHIQU_SERVICE_BASE_URL}/note/?user={user_id}&delete_flag=false&ordering=-update_time',
            headers=headers)
        json_req = json.loads(req.text)
        dct_ret = json_req.get('results')
        return dct_ret

    @staticmethod
    def query_favorite_notes(token):
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        req = requests.get(
            url=f'{SHIQU_SERVICE_BASE_URL}/note/?favorite=true&delete_flag=false&ordering=-update_time',
            headers=headers)
        json_req = json.loads(req.text)
        lst_ret = json_req.get('results')
        return lst_ret

    @staticmethod
    def query_trash_notes(token):
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        req = requests.get(
            url=f'{SHIQU_SERVICE_BASE_URL}/note/?delete_flag=true&ordering=-update_time',
            headers=headers
        )
        json_req = json.loads(req.text)
        lst_ret = json_req.get('results')
        return lst_ret

    @staticmethod
    def query_note_by_id(token, note_id) -> dict:
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        req = requests.get(
            url=f'{SHIQU_SERVICE_BASE_URL}/note_detail/{note_id}/',
            headers=headers)
        json_req = json.loads(req.text)
        return json_req

    @staticmethod
    def update_note(token, note_id, user_id, notebook_id, title, content,
                    note_type=NoteType.TextNote.value,
                    favorite=False,
                    delete_flag=False,
                    top_flag=False):
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        note_content_list = ['content', 'content', 'content', 'content', 'rich_content',
                             'table_content', 'outline_content', 'picture_content', 'outline_content',
                             'picture_content',
                             'outline_content']
        note_content_field = note_content_list[note_type]
        user_input = {'user': user_id,
                      'notebook': notebook_id,
                      'title': title,
                      note_content_field: content,
                      'note_type': note_type,
                      'favorite': favorite,
                      'delete_flag': delete_flag,
                      'top_flag': top_flag}
        req = requests.put(
            url=f'{SHIQU_SERVICE_BASE_URL}/note_detail/{note_id}/',
            headers=headers,
            data=user_input
        )
        return req

    @staticmethod
    def delete_note(token, note_id):
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        req = requests.delete(
            url=f'{SHIQU_SERVICE_BASE_URL}/note_detail/{note_id}/',
            headers=headers
        )
        return req.status_code == 204

    @staticmethod
    def update_note_favorite_status(token, note_id, favorite_status):
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        user_input = {'favorite': favorite_status}
        req = requests.patch(url=f'{SHIQU_SERVICE_BASE_URL}/note_detail/{note_id}/',
                             headers=headers,
                             data=user_input)
        return req

    @staticmethod
    def update_note_top_flag(token, note_id, top_flag):
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        user_input = {'top_flag': top_flag}
        req = requests.patch(
            url=f'{SHIQU_SERVICE_BASE_URL}/note_detail/{note_id}/',
            headers=headers,
            data=user_input
        )
        return req

    def update_note_delete_flag(token, note_id, delete_flag):
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        user_input = {'delete_flag': delete_flag}
        req = requests.patch(url=f'{SHIQU_SERVICE_BASE_URL}/note_detail/{note_id}/',
                             headers=headers,
                             data=user_input)
        return req

    @staticmethod
    def query_notebooks(token, user_id):
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        req = requests.get(
            url=f'{SHIQU_SERVICE_BASE_URL}/notebook?user={user_id}',
            headers=headers
        )
        json_req = json.loads(req.text)
        lst_ret = json_req.get('results')
        return lst_ret

    @staticmethod
    def add_notebook(token, user_id, notebook_name, parent_id=None):
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        user_input = {'name': notebook_name,
                      'user': user_id,
                      'parent': parent_id}
        req = requests.post(
            url=f'{SHIQU_SERVICE_BASE_URL}/notebook/',
            headers=headers,
            data=user_input
        )
        return req.status_code == 201

    @staticmethod
    def query_notes_by_notebook(token, notebook_id):
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        req = requests.get(
            url=f'{SHIQU_SERVICE_BASE_URL}/note/?notebook={notebook_id}&delete_flag=false&ordering=-update_time',
            headers=headers)
        json_req = json.loads(req.text)
        dct_ret = json_req.get('results')
        return dct_ret

    @staticmethod
    def query_notebook_by_id(token, notebook_id):
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        req = requests.get(
            url=f'{SHIQU_SERVICE_BASE_URL}/notebook/{notebook_id}/',
            headers=headers
        )
        json_req = json.loads(req.text)
        return json_req

    @staticmethod
    def search_note(token, user_id, keyword, ):
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        req = requests.get(
            url=f'{SHIQU_SERVICE_BASE_URL}/note/?search={keyword}&user={user_id}&ordering=-create_time',
            headers=headers)
        json_req = json.loads(req.text)
        lst_ret = json_req.get('results')
        return lst_ret

    @staticmethod
    def add_note(token, user_id, notebook_id, title, content, note_type=0):
        headers = {'Authorization': f'{SHIQU_SERVICE_AUTH_TYPE}{token}'}
        note_content_list = ['content', 'content', 'content', 'content', 'rich_content',
                             'table_content', 'outline_content', 'picture_content', 'outline_content',
                             'picture_content',
                             'outline_content']
        note_content_field = note_content_list[note_type]
        user_input = {'user': user_id,
                      'notebook': notebook_id,
                      'title': title,
                      note_content_field: content,
                      'note_type': note_type}
        req = requests.post(
            url=f'{SHIQU_SERVICE_BASE_URL}/note_detail/',
            headers=headers,
            data=user_input
        )
        return req
