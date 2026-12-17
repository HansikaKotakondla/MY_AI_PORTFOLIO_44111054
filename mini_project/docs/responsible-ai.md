# Responsible AI checks

- Privacy: only counts, averages, totals, category mode, and city-tier proportions are sent to AI.
- Stereotypes: personas use purchase aggregates, not gender, religion, region, caste, health, or other sensitive traits.
- Hallucinations: Groq output is schema-validated; invalid output uses a template fallback.
- False urgency: SMS copy avoids scarcity claims, deadlines, and guaranteed outcomes.
- Transparency: each output identifies Groq or template fallback as its source.
- Data safety: the dataset is synthetic, IDs are masked, and `.env.example` contains no secret.
