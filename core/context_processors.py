def user_profile_context(request):
    user = getattr(request, 'user', None)
    if user and user.is_authenticated and hasattr(user, 'profile'):
        return {'user_profile': user.profile}
    return {'user_profile': None}
