# from django.db.models.signals import post_save, pre_save
# from django.dispatch import receiver
# from .models import Bookappoinment1, AdminNotification, Schedule
#
#
# # @receiver(post_save, sender=Bookappoinment1)
# # def notify_admin_on_booking(sender, instance, created, **kwargs):
# #     if created:
# #         AdminNotification.objects.create(
# #             notification_type='new_booking',
# #             message=f'New booking by {instance.user.username} for "{instance.schedule.title}" on {instance.schedule.date}',
# #             booking=instance,
# #             schedule=instance.schedule
# #         )
# #         instance.schedule.update_status()
# #         if instance.schedule.is_full:
# #             AdminNotification.objects.create(
# #                 notification_type='schedule_full',
# #                 message=f'Schedule "{instance.schedule.title}" is now FULL',
# #                 schedule=instance.schedule
# #             )
# #     else:
# #         if instance.status == 2:
# #             AdminNotification.objects.create(
# #                 notification_type='booking_cancelled',
# #                 message=f'{instance.user.username} cancelled booking for "{instance.schedule.title}"',
# #                 booking=instance,
# #                 schedule=instance.schedule
# #             )
# #             instance.schedule.update_status()
#
#
# @receiver(pre_save, sender=Schedule)
# def auto_set_pt_slots(sender, instance, **kwargs):
#     if instance.session_type == 'pt':
#         instance.total_sessions = 1