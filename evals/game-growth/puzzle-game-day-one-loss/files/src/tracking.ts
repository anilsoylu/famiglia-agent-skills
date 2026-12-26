import { requestTrackingPermissionsAsync } from "expo-tracking-transparency";

export async function askForTracking() {
  await requestTrackingPermissionsAsync();
}
