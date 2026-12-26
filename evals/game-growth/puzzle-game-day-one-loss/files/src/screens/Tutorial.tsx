import { useState } from "react";
import { Pressable, Text, View } from "react-native";

const STEPS = [
  { target: "mirror", text: "This is a mirror. Tap it." },
  { target: "mirror", text: "Mirrors turn when you tap them. Tap again." },
  { target: "lamp", text: "This is the lamp. Tap it." },
  { target: "lantern", text: "This is Pip's lantern. Tap it." },
  { target: "moves", text: "These are your moves. Tap the number." },
  { target: "hint", text: "Hints cost 100 coins. Tap the hint button." },
  { target: "shop", text: "Need coins? Tap the shop." },
  { target: "pause", text: "You can pause here. Tap to finish." },
];

export function Tutorial({ onDone }: { onDone: () => void }) {
  const [step, setStep] = useState(0);
  const next = () => (step + 1 < STEPS.length ? setStep(step + 1) : onDone());

  return (
    <View>
      <Text>{STEPS[step].text}</Text>
      <Pressable testID={STEPS[step].target} onPress={next} />
    </View>
  );
}
