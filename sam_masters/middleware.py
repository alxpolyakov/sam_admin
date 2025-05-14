from django.http import HttpResponseRedirect
from django.urls import reverse, resolve
from django.conf import settings


class GroupAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            current_path = request.path

            # 1. Обработка неавторизованных пользователей
            if not request.user.is_authenticated:
                if current_path == reverse('account_login'):
                    return self.get_response(request)
                return HttpResponseRedirect(f"{reverse('account_login')}?next={current_path}")

            # 2. Перенаправление с login на домашнюю страницу
            if current_path == reverse('account_login'):
                return HttpResponseRedirect(self.get_user_home_page(request.user))

            # 3. Проверка существования URL
            try:
                url_name = resolve(current_path).url_name
            except:
                # Если URL не существует - перенаправляем на домашнюю
                return HttpResponseRedirect(self.get_user_home_page(request.user))

            # 4. Проверка прав для ограниченных URL
            if url_name in settings.GROUP_RESTRICTED_URLS:
                allowed_groups = settings.GROUP_RESTRICTED_URLS[url_name]
                user_groups = set(request.user.groups.values_list('name', flat=True))

                if not any(group in user_groups for group in allowed_groups):
                    return HttpResponseRedirect(self.get_user_home_page(request.user))

            return self.get_response(request)

        except Exception as e:
            # На всякий случай перехватываем все исключения и перенаправляем
            return HttpResponseRedirect(self.get_user_home_page(request.user))

    def get_user_home_page(self, user):
        """Возвращает URL домашней страницы с обработкой ошибок"""
        if not user.is_authenticated:
            return reverse('account_login')

        for group in settings.GROUP_PRIORITY:
            if user.groups.filter(name=group).exists():
                url_name = settings.HOME_PAGES_BY_GROUPS.get(group)
                if url_name:
                    try:
                        return reverse(url_name)
                    except:
                        continue

        # Резервный вариант, если ничего не найдено
        try:
            return reverse('home')
        except:
            return '/'
