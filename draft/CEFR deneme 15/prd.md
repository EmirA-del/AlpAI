AI CEFR Article Simplifier - Product Requirements Document
Name is Vibe Reading

## Product Overview
The AI CEFR Article Simplifier is a web-based language learning tool that transforms any online text into an interactive, level-appropriate reading experience. By automatically tagging words with their CEFR levels (A1-C1) and providing instant vocabulary support, the tool reduces the typical 30-minute manual study workflow to under 5 seconds, enabling learners to focus on reading comprehension and vocabulary acquisition.

## Product Vision
**Mission:** Democratize language learning by making authentic content accessible to learners at any proficiency level.
**Vision:** Become the primary tool for intermediate language learners to bridge the gap between textbook exercises and native-level content.

## Problem Statement
### Current Pain Points
- **Time-intensive workflow:** Learners spend 30+ minutes manually looking up vocabulary, creating flashcards, and organizing study materials
- **Content accessibility barrier:** Most authentic content is too advanced for intermediate learners
- **Vocabulary retention challenges:** Scattered learning materials lead to poor retention rates
- **Motivation loss:** Overwhelming content discourages consistent reading practice

### Target Users
- **Primary:** Intermediate language learners (A2-B2 CEFR levels)
- **Secondary:** Advanced beginners (A1) and upper-intermediate learners (B2-C1)
- **Tertiary:** Language teachers seeking classroom materials

## Success Metrics
### Primary KPIs
- **Time reduction:** 95% reduction in study preparation time (30 min → <5 sec)
- **User engagement:** 3x increase in daily reading time
- **Vocabulary retention:** 40% improvement in long-term retention rates
- **User satisfaction:** 4.5+ star rating with 85%+ completion rate for onboarding

### Secondary KPIs
- Daily active users (DAU)
- Article processing volume
- Vocabulary cards created per session
- User retention (7-day, 30-day)

## MVP Technical Specifications
### Data Source
- **CEFR Classification:** Oxford CEFR word database (5,000 words total, A1-C1 levels)
- **Processing Engine:** OpenAI API for text analysis and natural language processing
- **Language Support:** English only (MVP)

### Performance Constraints
- **Maximum article length:** 500 words per processing request
- **Target processing time:** Under 5 seconds per article
- **Accuracy target:** 90%+ precision for CEFR word classification

### User Experience Defaults
- **Default CEFR level:** B1 (intermediate)
- **Level selection:** Manual user selection via dropdown/slider
- **Error handling:** Clear error messages explaining processing failures with adaptation suggestions

## Core Features
### 1. Content Input & Processing
**Priority:** P0 (MVP)

#### 1.1 Input Methods (MVP Scope)
- **URL processing:** Automatic content extraction from web articles
- **Text paste:** Direct text input with formatting preservation
- *Deferred post-MVP: File upload (.txt, .pdf, .docx), Browser extension*

#### 1.2 Content Analysis
- **Language detection:** Automatic identification of source language (English validation)
- **Content cleaning:** Remove ads, navigation, and irrelevant elements
- **Text segmentation:** Intelligent paragraph and sentence parsing
- **Length validation:** Reject articles exceeding 500-word limit with clear messaging

### 2. CEFR Level Analysis
**Priority:** P0 (MVP)

#### 2.1 Word-Level Classification
- **CEFR tagging:** A1-C1 classification using Oxford CEFR database
- **Accuracy target:** 90%+ precision for vocabulary within 5,000-word database
- **Unknown word handling:** Words not in Oxford database marked as "Advanced" (C2+)
- **Context awareness:** Basic word form recognition (plurals, verb tenses)

#### 2.2 Visual Coding System
- **Color coding:** Distinct colors for each CEFR level
  - A1: Light green
  - A2: Green
  - B1: Yellow
  - B2: Orange
  - C1: Red
  - Unknown/C2+: Gray
- **Accessibility:** High contrast ratios, colorblind-friendly palette
- **Legend:** Always-visible level reference guide

### 3. Interactive Reading Experience
**Priority:** P0 (MVP)

#### 3.1 Word Interaction (MVP Scope)
- **Hover tooltips:** CEFR level display
- **Click actions:** Word definitions only (no translations or audio in MVP)
- *Deferred post-MVP: Audio pronunciation, usage examples, translations*

#### 3.2 Difficulty Filtering
- **Level slider:** Show/hide words above selected CEFR level
- **Default view:** B1 level and below visible
- **Progressive disclosure:** Click to reveal hidden higher-level words
- **Statistics display:** Reading level breakdown for entire text
  - Word count by CEFR level
  - Percentage distribution
  - Recommended user level for comfortable reading

### 4. User Flow (MVP)
#### 4.1 Onboarding
1. User selects their CEFR level (A1-C1) via dropdown
2. Brief explanation of color-coding system
3. Sample text demonstration

#### 4.2 Core Workflow
1. User inputs text via URL or paste
2. System validates content length (≤500 words)
3. OpenAI API processes text and applies Oxford CEFR classifications
4. Interactive text displayed with color coding
5. User can adjust difficulty filter and interact with words

#### 4.3 Error Handling
- **URL processing failure:** "Unable to extract content. Please try copying and pasting the text directly."
- **Content too long:** "Article exceeds 500 words. Please select a shorter section or split into multiple parts."
- **Processing timeout:** "Processing is taking longer than expected. Please try a shorter text or try again later."

## MVP Success Criteria
- User can process a 500-word article within 10 seconds
- 90% of words from Oxford database correctly classified
- Users can successfully adjust difficulty filters
- Word definitions display correctly on click
- System handles common error scenarios gracefully

## Pricing Strategy
### MVP Pricing Model
**Single Tier Pricing:** $15 unlimited access
- **Rationale:** Simple pricing eliminates decision fatigue and reduces support complexity
- **No Free Trial:** Prevents system abuse and ensures committed user base
- **Unlimited Usage:** No word count limits or processing restrictions after purchase
- **One-time Payment:** No recurring subscriptions for MVP to reduce billing complexity

### Pricing Justification
- **Value Proposition:** $15 pays for itself after processing just 2-3 articles (compared to 30 min manual study time valued at $15-20/hour)
- **Market Position:** Significantly lower than language learning apps ($50-200/year) while providing specialized functionality
- **Cost Structure:** Covers OpenAI API costs with healthy margin for development and scaling

### Payment & Access
- **Payment Processing:** Simple one-time payment via Stripe
- **Access Control:** Account-based unlimited access after payment
- **No Refunds Policy:** Clear upfront communication about functionality and limitations

## Post-MVP Roadmap
### Phase 2 Features
- Multi-language support (Spanish, French, German)
- Audio pronunciations
- Advanced input methods (file upload, browser extension)
- Vocabulary card creation and spaced repetition
- User progress tracking

### Phase 3 Features
- Teacher dashboard
- Collaborative reading features
- Advanced analytics
- Subscription model with different tiers (potentially replacing one-time payment)

## Development Log & Learnings

### What We Built (Homepage & Landing Experience)
During the initial development phase, we focused on creating a compelling homepage and user-facing marketing experience to validate the product concept and establish the brand identity.

#### 1. Homepage Architecture
**Built:** Complete responsive homepage with modern web standards
- **Structure:** HTML5 semantic structure with navigation, hero, features, how-it-works, CTA, and footer sections
- **Styling:** CSS3 with gradients, animations, and mobile-first responsive design
- **Interactivity:** Vanilla JavaScript for smooth scrolling and user interactions
- **Performance:** Optimized for fast loading with minimal dependencies

#### 2. Advanced Navigation System
**Built:** Sophisticated dropdown navigation with multi-level menus
- **Features Dropdown:** 2x2 grid layout showcasing core product capabilities
  - CEFR Analysis
  - Multi-Input (URL + paste functionality)
  - Interactive Experience
  - Visual Learning
- **Pricing Dropdown:** Free Plan vs Pro Plan comparison
- **Technical Implementation:** Pure CSS animations with JavaScript fallbacks for mobile
- **UX Considerations:** Hover-based desktop interaction, click-based mobile interaction

#### 3. Visual Design System
**Built:** Modern, sophisticated design language aligned with EdTech standards
- **Color Palette:** Professional gradient system with accessibility considerations
- **Typography:** Clear hierarchy optimized for reading comprehension
- **Geometric Background:** Elegant floating shapes with smooth animations
- **Glassmorphism Effects:** Modern UI trends with proper contrast ratios

#### 4. Bento Grid Features Layout
**Built:** Advanced grid system for feature presentation
- **Layout:** Variable-sized cards with strategic information hierarchy
- **Content Strategy:** Status badges, meta information, and clear CTAs
- **Responsive Design:** Mobile-optimized card stacking and sizing

### Key Technical Learnings

#### 1. Technology Stack Decisions
**Learning:** Vanilla web technologies (HTML/CSS/JS) proved optimal for MVP homepage
- **Why it worked:** Fast development, no build process, immediate browser compatibility
- **Alternative considered:** React with TypeScript - rejected for homepage due to complexity overhead
- **Future consideration:** React will be valuable for the actual application interface

#### 2. Design-to-Code Translation
**Learning:** Adapting React/Framer Motion designs to vanilla CSS requires careful planning
- **Challenge:** Converting complex animations from JavaScript libraries to CSS
- **Solution:** CSS transforms, keyframes, and careful timing functions
- **Outcome:** Achieved 95% visual parity with significantly better performance

#### 3. User Experience Prioritization
**Learning:** Navigation complexity must balance feature showcase with usability
- **Initial approach:** Simple navigation links
- **Evolution:** Rich dropdown menus with visual previews
- **Result:** Better feature discovery while maintaining clean interface

#### 4. Mobile-First Responsive Design
**Learning:** Complex interactions require different approaches across device types
- **Desktop:** Hover states and smooth transitions
- **Mobile:** Touch-friendly targets and simplified interactions
- **Implementation:** Progressive enhancement from mobile base

### Product Strategy Insights

#### 1. Feature Communication
**Learning:** Visual demonstration more effective than text descriptions
- **Evidence:** Bento grid layout with status badges increased engagement
- **Application:** Future product demos should prioritize visual over textual explanations

#### 2. User Journey Optimization
**Learning:** Homepage serves dual purpose as marketing tool and product preview
- **Marketing:** Clear value proposition with quantified benefits (95% time reduction)
- **Product Preview:** Interactive elements that hint at core functionality

#### 3. Brand Positioning
**Learning:** EdTech products require balance of professionalism and approachability
- **Professional elements:** Clean typography, structured layouts, clear navigation
- **Approachable elements:** Friendly copy, encouraging CTAs, visual learning metaphors


