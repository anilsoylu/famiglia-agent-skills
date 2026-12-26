import * as Notifications from "expo-notifications";

export async function askForNotifications() {
  await Notifications.requestPermissionsAsync();
}

const REMINDERS = [
  { hours: 20, body: "Pip is crying in the dark. Why did you leave?" },
  { hours: 44, body: "Pip's lantern is almost out. Only you can save Pip!" },
];

export async function scheduleReminders() {
  await Notifications.cancelAllScheduledNotificationsAsync();
  for (const { hours, body } of REMINDERS) {
    await Notifications.scheduleNotificationAsync({
      content: { title: "Pip's Lantern", body },
      trigger: { type: Notifications.SchedulableTriggerInputTypes.TIME_INTERVAL, seconds: hours * 3600 },
    });
  }
}
