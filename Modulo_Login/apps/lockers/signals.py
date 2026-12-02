"""Señales de casilleros."""
from django.contrib.auth import get_user_model
from django.db.models.signals import pre_delete
from django.dispatch import receiver

from .models import Locker


@receiver(pre_delete, sender=get_user_model())
def release_lockers_on_user_delete(sender, instance, **kwargs):
    """Al eliminar un usuario, sus casilleros quedan libres y sin código."""
    Locker.objects.filter(owner=instance).update(
        owner=None,
        claimed=False,
        code_enc='',
        door_state=Locker.DoorState.UNKNOWN,
        pin_fail_count=0,
        pin_locked_until=None,
    )
