/**
 * Journal types, motivations, and guided prompts configuration.
 *
 * Each journal type has:
 *  - id, name, icon, description
 *  - motivations: reasons a user might choose this type today
 *  - prompts: keyed by motivation ID, each an array of guided questions
 */

const JOURNAL_TYPES = [
  {
    id: "gratitude",
    name: "Gratitude",
    icon: "\u2728",
    description: "Focus on appreciation and the positive aspects of your life.",
    motivations: [
      {
        id: "uplift",
        label: "I want to lift my spirits",
        description: "Shift your focus toward the good things around you."
      },
      {
        id: "perspective",
        label: "I need a change of perspective",
        description: "Step back and see the bigger picture."
      },
      {
        id: "routine",
        label: "Building a daily gratitude habit",
        description: "Consistency helps gratitude become second nature."
      },
      {
        id: "relationships",
        label: "I want to appreciate the people in my life",
        description: "Reflect on the connections that matter to you."
      }
    ],
    prompts: {
      uplift: [
        "What is one small thing that happened today that made you smile, even briefly?",
        "Think of a comfort you usually take for granted. Why are you grateful for it right now?",
        "Who did something kind for you recently? How did it make you feel?",
        "What is one ability or strength you have that you're thankful for today?",
        "Describe a moment from this week when you felt genuinely content."
      ],
      perspective: [
        "What is a challenge you're currently facing? Can you find one hidden benefit in it?",
        "Think of something you have today that you once wished for. How does that feel?",
        "What would your life look like without one thing you currently take for granted?",
        "Describe a difficult experience from your past that taught you something valuable.",
        "If a friend were living your life, what might they be grateful for that you overlook?"
      ],
      routine: [
        "List three things you're grateful for today -- big or small.",
        "What is one thing about your morning that you appreciated?",
        "Who is someone you interacted with today that you're thankful for?",
        "What is something in your environment right now that brings you comfort?",
        "Name one thing about your health or body that you're grateful for."
      ],
      relationships: [
        "Who is someone who has positively influenced your life? What did they teach you?",
        "Think of a friend or family member. What is one quality about them you truly value?",
        "When was the last time someone made you laugh? Describe that moment.",
        "Write about a time someone supported you when you needed it most.",
        "Who in your life makes you feel truly seen and understood? Why?"
      ]
    }
  },
  {
    id: "reflective",
    name: "Reflective",
    icon: "\uD83E\uDE9E",
    description: "Look inward, examine experiences, and discover patterns in your life.",
    motivations: [
      {
        id: "growth",
        label: "I want to learn from my experiences",
        description: "Extract wisdom from what you've been through."
      },
      {
        id: "clarity",
        label: "I need clarity on a situation",
        description: "Untangle your thoughts about something specific."
      },
      {
        id: "patterns",
        label: "I want to understand my patterns",
        description: "Spot recurring behaviors or thought cycles."
      },
      {
        id: "milestone",
        label: "I'm at a turning point or milestone",
        description: "Take stock of where you've been and where you're headed."
      }
    ],
    prompts: {
      growth: [
        "What is a recent experience that challenged you? What did you learn from it?",
        "Think of a mistake you made recently. If you could respond again, what would you do differently?",
        "What belief or assumption have you reconsidered lately? What prompted the change?",
        "Describe a moment this week when you stepped outside your comfort zone. What happened?",
        "What is one thing you know now that you wish you had known a year ago?"
      ],
      clarity: [
        "Describe the situation that's on your mind in simple, factual terms. What actually happened?",
        "What emotions are coming up for you around this situation? Name each one.",
        "What is the outcome you're hoping for? What's standing in the way?",
        "If you removed fear from the equation, what would you do?",
        "Imagine advising a close friend in this same situation. What would you tell them?"
      ],
      patterns: [
        "Is there a situation that keeps repeating in your life? Describe it without judgment.",
        "When you feel stressed, what is your go-to reaction? Is that reaction serving you?",
        "Think about your last three conflicts. Do you notice any common threads?",
        "What stories do you tend to tell yourself when things go wrong?",
        "When do you feel most like yourself? When do you feel least like yourself? What's different?"
      ],
      milestone: [
        "Where were you one year ago compared to today? What has changed?",
        "What are you most proud of as you look back on this chapter of your life?",
        "What are you ready to let go of as you move forward?",
        "If this milestone is a door, what are you closing? What are you opening?",
        "Write a letter to your future self about what this moment means to you."
      ]
    }
  },
  {
    id: "goal-setting",
    name: "Goal Setting",
    icon: "\uD83C\uDFAF",
    description: "Clarify your intentions, plan your path, and track your progress.",
    motivations: [
      {
        id: "new-goal",
        label: "I want to define a new goal",
        description: "Get clear on what you're aiming for."
      },
      {
        id: "stuck",
        label: "I'm feeling stuck on a goal",
        description: "Work through obstacles and find your next step."
      },
      {
        id: "progress",
        label: "I want to check in on my progress",
        description: "Celebrate wins and recalibrate as needed."
      },
      {
        id: "prioritize",
        label: "I need to prioritize what matters",
        description: "Cut through the noise and focus on what counts."
      }
    ],
    prompts: {
      "new-goal": [
        "What do you want to achieve? Describe it as specifically as you can.",
        "Why does this goal matter to you? What will it change in your life?",
        "What is the smallest first step you could take toward this goal today?",
        "What obstacles do you anticipate? How might you handle them?",
        "Imagine you've achieved this goal. How does your daily life look different?"
      ],
      stuck: [
        "What specifically feels stuck right now? Describe the blockage.",
        "When did you last make progress on this goal? What was different then?",
        "Are you holding yourself to an unrealistic standard? What would 'good enough' look like?",
        "What is one thing you could try differently this week?",
        "Who could help you move forward? What would you ask them for?"
      ],
      progress: [
        "What progress have you made since your last check-in? List everything, no matter how small.",
        "What worked well? What strategies or habits helped you move forward?",
        "What didn't go as planned? What can you learn from that?",
        "On a scale of 1-10, how motivated do you feel? What would raise that number by one?",
        "What is your focus for the next stretch? Name your top priority."
      ],
      prioritize: [
        "List everything competing for your attention right now.",
        "Of that list, which items align with your core values? Which don't?",
        "If you could only accomplish one thing this month, what would it be and why?",
        "What are you doing out of obligation that you could let go of or delegate?",
        "What would your ideal week look like if you protected your time for what matters most?"
      ]
    }
  },
  {
    id: "emotional",
    name: "Emotional Processing",
    icon: "\uD83C\uDF0A",
    description: "Work through your feelings in a safe, structured way.",
    motivations: [
      {
        id: "overwhelm",
        label: "I'm feeling overwhelmed",
        description: "Slow down and sort through what you're carrying."
      },
      {
        id: "specific-feeling",
        label: "I need to process a specific emotion",
        description: "Give space to something you've been holding."
      },
      {
        id: "release",
        label: "I need to let something go",
        description: "Write it out and move toward release."
      },
      {
        id: "self-compassion",
        label: "I want to be kinder to myself",
        description: "Practice self-compassion through writing."
      }
    ],
    prompts: {
      overwhelm: [
        "Take a deep breath. Now, what is weighing on you the most right now?",
        "List everything on your plate. Don't filter -- just get it all out.",
        "Of everything you listed, what is within your control? What isn't?",
        "What is one thing you can remove, postpone, or ask for help with?",
        "What would it feel like to give yourself permission to do less today?"
      ],
      "specific-feeling": [
        "Name the emotion you're feeling. Where do you notice it in your body?",
        "When did this feeling start? What triggered it?",
        "What is this emotion trying to tell you? What does it need?",
        "Have you felt this way before? What helped you last time?",
        "If this emotion could speak, what would it say to you?"
      ],
      release: [
        "What are you holding onto that no longer serves you?",
        "Why has it been hard to let this go? What are you afraid of losing?",
        "Write everything you want to say about this -- unfiltered, no judgment.",
        "What would your life look like once you've released this?",
        "Write a permission slip to yourself: 'I give myself permission to...'"
      ],
      "self-compassion": [
        "What are you being hard on yourself about right now?",
        "If your best friend were in your shoes, what would you say to comfort them?",
        "Name three things you did well today, even if they seem small.",
        "What do you need to hear right now that no one is saying?",
        "Write yourself a short note of encouragement as if from someone who loves you deeply."
      ]
    }
  },
  {
    id: "shadow",
    name: "Shadow Work",
    icon: "\uD83C\uDF11",
    description: "Explore the hidden, repressed, or unconscious parts of yourself with honest curiosity.",
    motivations: [
      {
        id: "triggers",
        label: "Something triggered a strong reaction in me",
        description: "Examine what's underneath an outsized emotional response."
      },
      {
        id: "recurring",
        label: "I keep repeating a behavior I don't like",
        description: "Dig into the root of a pattern you want to understand."
      },
      {
        id: "projection",
        label: "I'm bothered by a trait I see in someone else",
        description: "Explore whether what you dislike in others reflects something within."
      },
      {
        id: "integration",
        label: "I want to accept a part of myself I've been rejecting",
        description: "Move toward wholeness by embracing what you've pushed away."
      }
    ],
    prompts: {
      triggers: [
        "Describe the situation that triggered you. What exactly happened, and how did you react?",
        "What emotion came up most strongly? Try to name the feeling beneath the surface one -- what's under the anger, the frustration, or the hurt?",
        "Does this reaction remind you of anything from your past? When did you first feel this way?",
        "What story are you telling yourself about this situation? Is there another way to read it?",
        "What would it look like to respond from your calmest, most grounded self next time?"
      ],
      recurring: [
        "Describe the behavior pattern without judging yourself. What do you do, and when does it tend to show up?",
        "What need is this behavior trying to meet? What does it protect you from?",
        "When did this pattern start? Can you trace it back to a specific experience or period in your life?",
        "If this behavior could speak, what would it say it's doing for you?",
        "What would you need to feel safe enough to try a different response? What's one small step toward that?"
      ],
      projection: [
        "Who is bothering you, and what specific trait or behavior gets under your skin?",
        "Be honest: is there any version of this trait in yourself, even a small or hidden one? Describe it without judgment.",
        "Why might this trait feel threatening or uncomfortable to you? What does it challenge about how you see yourself?",
        "Think of someone you admire. Do they have a shadow side too? How does that change your view of them?",
        "What would it mean to accept that this quality exists in you, even a little? Write what that acceptance might look like."
      ],
      integration: [
        "What part of yourself have you been pushing away, hiding, or feeling ashamed of?",
        "Where did you first learn that this part of you was unacceptable? Who taught you that?",
        "How has rejecting this part of yourself cost you? What has it prevented you from doing or being?",
        "Write a letter to this rejected part of yourself. Start with: 'I see you, and...'",
        "Imagine fully accepting this part of yourself. How would your daily life change? How would you feel walking through the world?"
      ]
    }
  },
  {
    id: "creative",
    name: "Creative Writing",
    icon: "\uD83D\uDD8B\uFE0F",
    description: "Explore imagination, play with words, and express yourself freely.",
    motivations: [
      {
        id: "inspiration",
        label: "I want to spark my creativity",
        description: "Jumpstart your imagination with a creative prompt."
      },
      {
        id: "expression",
        label: "I want to express something I can't say directly",
        description: "Use metaphor and story to say what plain words can't."
      },
      {
        id: "play",
        label: "I just want to have fun with words",
        description: "No pressure, no rules -- just enjoy writing."
      },
      {
        id: "explore",
        label: "I want to explore a 'what if' scenario",
        description: "Let your mind wander into alternative possibilities."
      }
    ],
    prompts: {
      inspiration: [
        "Describe a color without naming it. What does it feel like, taste like, sound like?",
        "Write about an ordinary object as if seeing it for the first time.",
        "You open a door you've never noticed before. What's on the other side?",
        "Write a conversation between your present self and your 10-year-old self.",
        "Describe today's weather as if it were a character in a story. What's its mood?"
      ],
      expression: [
        "If your current emotions were a landscape, what would it look like?",
        "Write a short letter from one part of yourself to another.",
        "Describe something you're going through as if it were happening to a fictional character.",
        "Turn a recent memory into a poem -- it doesn't need to rhyme.",
        "If your life right now were a song, what would the chorus be?"
      ],
      play: [
        "Write the worst opening line for a novel you can think of. Then make it even worse.",
        "Pick two random words: now write a paragraph that connects them in an unexpected way.",
        "Describe your day as if narrated by a nature documentary host.",
        "Write a six-word story. Then write five more.",
        "Invent a new word. Define it, use it in a sentence, and give its origin story."
      ],
      explore: [
        "What if you woke up tomorrow with a skill you've always wanted? Describe your day.",
        "What if you could send a one-page letter to anyone in history? Who and what would you write?",
        "What if your city/town was suddenly abandoned? Describe walking through it alone.",
        "What if you could relive one day from your past -- but change one decision? What happens?",
        "What if animals could talk but only to you? Describe your first conversation."
      ]
    }
  },
  {
    id: "morning-pages",
    name: "Morning Pages",
    icon: "\u2600\uFE0F",
    description: "Stream of consciousness writing to clear your mind and start fresh.",
    motivations: [
      {
        id: "clear-mind",
        label: "I need to clear my head",
        description: "Dump everything out of your brain onto the page."
      },
      {
        id: "intention",
        label: "I want to set an intention for the day",
        description: "Start with purpose and direction."
      },
      {
        id: "anxiety",
        label: "I'm feeling anxious about the day ahead",
        description: "Name your worries so they have less power."
      },
      {
        id: "energy",
        label: "I want to check in with my energy level",
        description: "Tune into how you're feeling before the day takes over."
      }
    ],
    prompts: {
      "clear-mind": [
        "Start writing whatever comes to mind. Don't stop, don't edit, don't judge. Just write.",
        "What's the first thought that popped into your head this morning?",
        "What's cluttering your mind right now? List every thought, worry, or idea.",
        "If you could empty your brain into a box, what would be in it?",
        "Write without stopping for the next few minutes. Begin with: 'Right now, I...' "
      ],
      intention: [
        "What is one word you want to define today? Why that word?",
        "What would make today feel successful to you?",
        "What is one thing you want to bring more of into your day?",
        "If today were a chapter in your life, what would you title it?",
        "What promise can you make to yourself today that you can realistically keep?"
      ],
      anxiety: [
        "What are you worried about today? Name each worry specifically.",
        "For each worry you named, ask: what's the worst that could realistically happen?",
        "What is within your control today? Focus on just those things.",
        "Write down one thing you know to be true, even when anxiety says otherwise.",
        "What has helped you manage anxiety in the past? Can you use that strategy today?"
      ],
      energy: [
        "On a scale of 1-10, how would you rate your energy right now? No judgment.",
        "How did you sleep? How does your body feel this morning?",
        "What is one thing that would raise your energy today?",
        "What activities tend to drain you? Which ones recharge you? How can you plan accordingly?",
        "If your body could talk to you right now, what would it ask for?"
      ]
    }
  }
];
