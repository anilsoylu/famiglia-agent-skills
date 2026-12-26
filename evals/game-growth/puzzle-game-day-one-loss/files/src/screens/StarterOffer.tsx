import { useEffect, useState } from "react";
import { Button, Text, View } from "react-native";
import { track } from "../analytics";
import { buy } from "../native/store";

const OFFER_MS = 15 * 60 * 1000;

export function StarterOffer({ onClose }: { onClose: () => void }) {
  const [endsAt] = useState(() => Date.now() + OFFER_MS);
  const [now, setNow] = useState(Date.now());

  useEffect(() => {
    track("starter_offer_shown");
    const timer = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(timer);
  }, []);

  const left = Math.max(0, Math.round((endsAt - now) / 1000));

  return (
    <View>
      <Text>ONE TIME ONLY! 80% OFF</Text>
      <Text>Ends in {Math.floor(left / 60)}:{String(left % 60).padStart(2, "0")}</Text>
      <Button title="Buy for $4.99" onPress={() => buy("starter_pack").then(() => track("starter_offer_bought"))} />
      <Button title="No thanks" onPress={onClose} />
    </View>
  );
}
