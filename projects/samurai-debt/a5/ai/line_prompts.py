# พรอมต์สั้นต่อบรรทัด: บรรยายสิ่งที่อยู่ในภาพของผู้ใช้ + การเคลื่อนไหว (ถ้าบรรยายฉากอื่น AI จะตัดภาพไปฉากใหม่)
import json
S = "2D cel-shaded cartoon animation with thick clean black outlines and flat colors, characters with round white heads. "
E = " One continuous shot, no cuts, smooth natural motion."
P = {
 1: "A samurai stands in an Edo street beside a towering stack of paper bills. The stack wobbles and loose papers flutter down around him; he trembles, sweats and stares at the pile in panic. Static camera.",
 2: "A samurai sits on a wooden bench in a spring Edo street with Mount Fuji behind and cherry petals drifting. He yawns widely with his cheek on his hand, bored, while townspeople stroll in the background. Slow camera push-in.",
 3: "In a tatami room a samurai carries a big straw rice bale and looks confused, a question mark above his head; a kneeling steward smiles and gestures toward him. The samurai shifts the heavy bale and tilts his head. Static camera.",
 4: "Close-up of a samurai hugging a heavy straw rice bale, puzzled, with a question mark above his head. He looks down at the bale and blinks, a sweat drop slides down his face. Slow push-in.",
 5: "At a riverside rice shop counter the samurai pushes a rice bale forward; the merchant in a green kimono behind the counter flicks an abacus and slides a few small coins across. Boats drift on the canal behind. Static camera.",
 6: "In the rice shop the samurai bows with his hands pressed together, pleading, while the smiling merchant holds out a paper contract and nods slyly. Static camera.",
 7: "In a rice shop a worried samurai stands beside a wooden counter with a stack of paper contracts; more papers keep dropping onto the stack and it grows taller. The samurai sighs and his shoulders droop. Static camera.",
 8: "In a shabby room full of colorful paper umbrellas and hanging paper lanterns, the samurai kneels and carefully paints an umbrella frame with a brush. The lanterns sway gently. Static camera.",
 9: "Close-up of the samurai frowning in concentration as he brushes paint onto a bamboo umbrella frame, colorful umbrellas around him, lanterns swaying. Slow push-in.",
 10: "Close-up of a chubby merchant in a green kimono laughing happily and rubbing his hands together behind piles of money and an abacus. He bounces with joy. Static camera.",
 11: "A shogunate official in black stands on a wooden platform holding up a glowing scroll; golden rays of light burst behind him while the crowd below looks up in awe. Slow push-in.",
 12: "A crowd of townspeople and a samurai cheer wildly below the platform, throwing their arms up and jumping with joy under the glowing scroll. Static camera.",
 13: "In an empty Edo street the samurai stands alone holding a limp empty purse while shopkeepers slam their doors shut; dust and a dry leaf blow past. Static camera.",
 14: "At sunset in an Edo street the samurai proudly raises his shining katana, which sparkles, while an empty cloth purse dangles and flaps from his other hand. Slow push-in.",
}
json.dump({str(k): S + v + E for k, v in P.items()}, open("line_prompts.json", "w"), indent=1)
