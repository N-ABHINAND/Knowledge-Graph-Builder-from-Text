import spacy
from spacy.matcher import Matcher

class NLPEngine:
    def __init__(self, model_name="en_core_web_sm"):
        """Initialize SpaCy model."""
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            print(f"Downloading {model_name}...")
            from spacy.cli import download
            download(model_name)
            self.nlp = spacy.load(model_name)
        
        # Automatically merge entities like "Bill Gates" into single tokens
        if "merge_entities" not in self.nlp.pipe_names:
            self.nlp.add_pipe("merge_entities")

    def extract_data(self, text):
        """
        Process text and return unique Entities and Relationships.
        Returns:
            entities: dict of {id: {label, name, color}}
            relationships: list of (source, relation, target)
        """
        doc = self.nlp(text)
        
        entities = {}
        relationships = []
        name_map = {} 
        exclusion_keywords = ["Tower", "Bridge", "Building", "Statue", "River", "Park", "Both", "All", "Many", "The", "Those", "He", "She", "They", "It", "We", "You", "Me", "Him", "Her", "Them", "Us"]
        role_keywords = ["CEO", "Founder", "Manager", "Developer", "Engineer", "Director", "President", "Lead", "Chief", "Analyst", "Architect", "Scientist", "Designer", "Officer"]
        additional_exclusions = ["office", "team", "final", "release", "project", "documentation", "testing", "handle"]
        non_location_suffixes = ["University", "Institute", "College", "School", "Science", "Department", "Certification", "System", "Software", "Group", "Team", "Branch", "Services", "Solutions", "Technology", "Technologies", "Corporation", "Corp", "Inc", "Limited", "Ltd", "Club", "Association", "Organization", "Academy"]

        # 1. First Pass: Identify and Consolidate Entities
        raw_entities = {}
        for ent in doc.ents:
            label = ent.label_
            text = ent.text
            
            # Check if it's a known role
            if any(role.lower() in text.lower() for role in role_keywords):
                label = "ROLE"

            if any(kw in text for kw in exclusion_keywords):
                continue 
            
            raw_entities[text] = {
                "label": label,
                "name": text
            }
            
            # SUB-ENTITY EXTRACTION: Extract location parts from multi-word entities
            # regardless of label (helps if ORG is mislabeled as UNKNOWN or GPE)
            # BUT avoid doing this for PERSON names (don't split names into locations)
            parts = text.split()
            if len(parts) > 1 and label != 'PERSON':
                # If last part is capitalized, try to extract it as a separate entity (likely GPE)
                loc_candidate = parts[-1]
                if loc_candidate[0].isupper() and loc_candidate.lower() not in [k.lower() for k in exclusion_keywords]:
                    if loc_candidate not in raw_entities and loc_candidate not in non_location_suffixes:
                        raw_entities[loc_candidate] = {"label": "GPE", "name": loc_candidate}

        # CONSOLIDATION: Map "Bill" -> "Bill Gates"
        # We allow merging even if labels differ (AI often tags "Satya" as GPE but "Satya Nadella" as PERSON)
        sorted_names = sorted(raw_entities.keys(), key=len, reverse=True)
        canonical_entities = {}
        name_map = {} 

        for name in sorted_names:
            found_alias = False
            for canon in canonical_entities:
                # NEVER consolidate a GPE into a non-GPE (like ORG or UNKNOWN)
                # This ensures "New York" stays separate from "Google New York"
                if raw_entities[name]['label'] == 'GPE' and canonical_entities[canon]['label'] != 'GPE':
                    continue
                    
                if name in canon.split():
                    name_map[name] = canon
                    found_alias = True
                    break
            
            if not found_alias:
                canonical_entities[name] = raw_entities[name]
                name_map[name] = name
                parts = name.split()
                if len(parts) > 1:
                    for p in parts:
                        if len(p) > 2 and p[0].isupper():
                            name_map[p] = name

        # Prep Final Entities Dict
        entities = {}
        for name, data in canonical_entities.items():
            color = "#a5b1c2"
            if data['label'] == "PERSON": color = "#e74c3c"
            elif data['label'] == "ORG": color = "#3498db"
            elif data['label'] in ["GPE", "LOC", "FAC"]: color = "#2ecc71"
            elif data['label'] == "ROLE": color = "#f1c40f" # Yellow for Roles
            
            entities[name] = {
                "label": data['label'],
                "name": name,
                "color": color
            }

        # 2. Extract Relationships
        last_person = None 
        # Track established PERSON entities for pronoun resolution
        people_pool = [ent['name'] for ent in entities.values() if ent['label'] == 'PERSON']
        
        for sent_idx, sent in enumerate(doc.sents):
            # FIND ALL POTENTIAL SUBJECTS
            subjects = []
            
            # Context-aware recent people (entities in THIS or PREVIOUS sentence)
            recent_people = [name for name in people_pool if name in sent.text or (last_person and name == last_person)]
            # Fallback to last few people if none in current sentence
            if not recent_people:
                recent_people = people_pool[-2:] if people_pool else []
            for token in sent:
                if token.text in exclusion_keywords: continue
                
                if token.dep_ in ["nsubj", "nsubjpass"]: subjects.append(token)
                elif token.dep_ == "conj" and token.head.dep_ in ["nsubj", "nsubjpass"]:
                    subjects.append(token)
            
            # Special case: "Both Satya and Sundar" where "Both" is subject
            # We add its children (names) to subjects
            for token in sent:
                if token.text in ["Both", "All"] and token.dep_ == "nsubj":
                    for child in token.children:
                        if child.pos_ == "PROPN": subjects.append(child)

            for sub_token in subjects:
                raw_name = self._get_full_compound_name(sub_token)
                resolved_names = [name_map.get(raw_name, raw_name)]
                
                # PRONOUN RESOLUTION
                if sub_token.pos_ == "PRON":
                    text_lower = raw_name.lower()
                    if text_lower in ["he", "she", "him", "her"] and last_person:
                        resolved_names = [last_person]
                    elif text_lower in ["they", "them"] and recent_people:
                        # Filter out the current last_person if it's already in the list
                        # Actually just use all recent_people as they are the context
                        resolved_names = list(set(recent_people))
                    else:
                        # Skip pronouns that can't be resolved
                        continue

                for subject_name in resolved_names:
                    if subject_name not in entities:
                        is_person = sub_token.pos_ == "PROPN" or subject_name in recent_people
                        label = "PERSON" if is_person else "UNKNOWN"
                        entities[subject_name] = {
                            "label": label, 
                            "name": subject_name, 
                            "color": "#e74c3c" if label=="PERSON" else "#95a5a6"
                        }
                    
                    if entities[subject_name]['label'] == "PERSON":
                        last_person = subject_name

                # FACT EXTRACTION
                root = sub_token.head
                found_targets = set()
                queue = [(root, "RELATED_TO")]
                visited = set()
                
                while queue:
                    token, rel_hint = queue.pop(0)
                    if token.i in visited: continue
                    visited.add(token.i)
                    
                    target_raw = self._get_full_compound_name(token)
                    target_name = name_map.get(target_raw, target_raw)
                    
                    # Force Add Attributes (Roles like "tech leaders")
                    if token.dep_ == "attr" and target_name not in entities:
                         entities[target_name] = {"label": "ROLE", "name": target_name, "color": "#f39c12"}

                    if (target_name[0].isupper() or token.dep_ in ["dobj", "pobj"]) and target_name not in entities and len(target_name) > 1:
                         # Still check exclusions to avoid "They" etc. staying in relationships loop
                         if target_name not in exclusion_keywords and target_name.lower() not in additional_exclusions:
                            entities[target_name] = {"label": "UNKNOWN", "name": target_name, "color": "#95a5a6"}

                    if target_name in entities and target_name != subject_name:
                        label = entities[target_name]['label']
                        final_rel = rel_hint
                        
                        # REFINE RELATION based on Subject's roles or the context
                        if label == "ORG":
                            # Default
                            final_rel = "WORKS_AT"
                            
                            # If we have a specific verb, use its lemma (uppercase)
                            # Only if we don't have a better hint
                            if final_rel == "RELATED_TO" and root.lemma_ not in ["be", "have", "do"]:
                                final_rel = root.lemma_.upper()
                            
                            # Specific overrides
                            if root.lemma_ in ["own", "possess"]: final_rel = "OWNS"
                            elif root.lemma_ in ["found", "establish"]: final_rel = "FOUNDED"
                            elif root.lemma_ in ["lead", "guide", "direct"]: final_rel = "LEADS"
                            elif root.lemma_ in ["study", "learn", "educate"]: final_rel = "STUDIED_AT"
                            
                            # Search through existing relations for this subject to see if they have a 'leading' role
                            for r_src, r_type, r_tgt, _ in relationships:
                                if r_src == subject_name and r_type == "HAS_ROLE":
                                    role_lower = r_tgt.lower()
                                    if "owner" in role_lower: final_rel = "OWNS"
                                    elif "founder" in role_lower: final_rel = "FOUNDED"
                                    elif "ceo" in role_lower or "leader" in role_lower or "head" in role_lower: 
                                        final_rel = "LEADS"

                        elif label in ["GPE", "LOC", "FAC"]: final_rel = "LOCATED_IN"
                        elif label == "ROLE": final_rel = "HAS_ROLE"
                        else:
                            # For UNKNOWN or other types, use the verb lemma if it's not a helper verb
                            # Only overwrite if we don't have a good hint yet
                            if final_rel == "RELATED_TO" and root.lemma_ not in ["be", "have", "do"]:
                                final_rel = root.lemma_.upper()
                        
                        relationships.append((subject_name, final_rel, target_name, sent_idx))
                        found_targets.add(target_name)

                    for child in token.children:
                        if child in subjects and child != sub_token: continue
                        
                        # Propagate existing hint by default
                        next_rel = rel_hint if rel_hint != "RELATED_TO" else "RELATED_TO"

                        if child.dep_ == "prep":
                             if target_name in entities and entities[target_name]['label'] == "ROLE":
                                 # Link Role -> Org
                                 role_low = target_name.lower()
                                 if child.text in ["of", "at", "for", "from"]:
                                     if "owner" in role_low: next_rel = "OWNS"
                                     elif "founder" in role_low: next_rel = "FOUNDED"
                                     elif "ceo" in role_low or "leader" in role_low: next_rel = "LEADS"
                                     else: next_rel = "WORKS_AT"
                             elif child.text in ["in", "at"]: next_rel = "LOCATED_IN"
                             elif child.text in ["from"]: next_rel = "RECEIVED_FROM"
                        
                        queue.append((child, next_rel))

        # 3. Final Cleanup, Deduplication & Relationship Inferencing
        clean_entities = []
        valid_names = set()
        
        # Consolidation Pass 2: Handle overlaps like "office" vs "Mumbai office"
        # and "Senior" vs "Senior Developer"
        final_entities_map = {}
        sorted_ent_names = sorted(entities.keys(), key=len, reverse=True)
        
        for name in sorted_ent_names:
            ent = entities[name]
            is_sub = False
            for canon in final_entities_map:
                # NEVER consolidate a GPE into a non-GPE
                if ent['label'] == 'GPE' and final_entities_map[canon]['label'] != 'GPE':
                    continue
                
                # Check for container relationship or alias
                # e.g., "Google" is part of "Google London"
                # BUT don't merge them if one is a GPE and the other is not
                if name == canon:
                    is_sub = True
                    break
                
                if name in canon.split():
                    # Only merge if labels are compatible or one is UNKNOWN
                    canon_label = final_entities_map[canon]['label']
                    if ent['label'] == canon_label or ent['label'] == "UNKNOWN" or canon_label == "UNKNOWN":
                        is_sub = True
                        break
            
            if not is_sub:
                final_entities_map[name] = ent

        # Update valid_names and clean_entities
        for name, ent in final_entities_map.items():
            if name.lower() not in additional_exclusions and len(name) > 2:
                clean_entities.append(ent)
                valid_names.add(name)

        # Infer relationships: If any entity contains another entity that is a GPE/LOC
        inferred_rels = []
        for name_a in valid_names:
            ent_a = final_entities_map[name_a]
            # If name_a is likely an ORG or location container (ORGs and UNKNOWNs)
            if ent_a['label'] in ['ORG', 'UNKNOWN']:
                for name_b in valid_names:
                    if name_a == name_b: continue
                    ent_b = final_entities_map[name_b]
                    # If name_b is a location and is contained within name_a
                    if ent_b['label'] in ["GPE", "LOC", "FAC"] and name_b in name_a:
                        inferred_rels.append((name_a, "LOCATED_IN", name_b, -1)) # -1 for inferred

        final_rels = []
        seen = set()
        
        # Add extracted relationships
        for item in relationships:
            # Item is (src, rel, tgt, sent_idx)
            src = item[0]
            rel = item[1]
            tgt = item[2]
            sent_idx = item[3] if len(item) > 3 else -1

            src_canon = name_map.get(src, src)
            tgt_canon = name_map.get(tgt, tgt)
            
            # Use canonical names from the consolidated map
            src_final = None
            tgt_final = None
            for name in valid_names:
                if src_canon == name or src_canon in name.split(): src_final = name
                if tgt_canon == name or tgt_canon in name.split(): tgt_final = name
            
            src_final = src_final or src_canon
            tgt_final = tgt_final or tgt_canon

            if src_final in valid_names and tgt_final in valid_names and src_final != tgt_final:
                pair = (src_final, tgt_final, rel)
                if pair not in seen:
                    final_rels.append((src_final, rel, tgt_final, sent_idx))
                    seen.add(pair)
        
        # Add inferred relationships
        for src, rel, tgt, idx in inferred_rels:
            pair = (src, tgt, rel)
            if pair not in seen:
                final_rels.append((src, rel, tgt, idx))
                seen.add(pair)

        return clean_entities, final_rels

    def _get_full_compound_name(self, token):
        """Get 'Project Alpha' instead of just 'Alpha'."""
        # This is a simple gathering of compound children
        parts = [token.text]
        # Check left compounds
        for child in token.lefts:
            if child.dep_ == "compound":
                parts.insert(0, child.text)
        # Check right compounds
        for child in token.rights:
            if child.dep_ == "compound":
                parts.append(child.text)
        return " ".join(parts)

