import { useEffect, useState } from "react";
import { Image, Text, View } from "react-native";

const PANEL_MS = 5000;

const PANELS = [
  "Long ago, the valley was full of light.",
  "Every house had a lantern.",
  "Every lantern had a keeper.",
  "Then the long night came.",
  "One by one, the lanterns went out.",
  "The keepers left the valley.",
  "Only the smallest keeper stayed.",
  "The smallest keeper was called Pip.",
  "And Pip was afraid of the dark.",
];

export function StoryIntro({ onDone }: { onDone: () => void }) {
  const [panel, setPanel] = useState(0);

  useEffect(() => {
    const timer = setTimeout(() => (panel + 1 < PANELS.length ? setPanel(panel + 1) : onDone()), PANEL_MS);
    return () => clearTimeout(timer);
  }, [panel]);

  return (
    <View>
      <Image source={{ uri: `asset:/story/${panel + 1}.png` }} />
      <Text>{PANELS[panel]}</Text>
    </View>
  );
}
