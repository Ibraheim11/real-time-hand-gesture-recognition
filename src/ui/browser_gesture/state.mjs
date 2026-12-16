export const LABELS = ["Closed_Fist","Open_Palm","Pointing_Up","Thumb_Down","Thumb_Up","Victory","ILoveYou"];
export function classify(result) {
  if (!Array.isArray(result?.landmarks))
    return {state:"invalid_input",label:null,confidence:null};
  const hands = result.landmarks.length;
  if (!hands) return {state:"no_hand",label:null,confidence:null};
  if (hands > 1) return {state:"multiple_hands",label:null,confidence:null};
  const top = result.gestures?.[0]?.[0];
  const score = top?.score;
  if (!Number.isFinite(score) || score < 0 || score > 1)
    return {state:"unknown",label:null,confidence:null};
  if (!LABELS.includes(top.categoryName) || score < .5)
    return {state:"unknown",label:null,confidence:score};
  return {state:"recognized",label:top.categoryName,confidence:top.score};
}
export function stopTracks(stream) { stream?.getTracks().forEach(track => track.stop()); }
