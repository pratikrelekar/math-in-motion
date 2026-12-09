"""
Which recording belongs to which scene, what it says, and where each caption's
voice clip begins.

  text    the script as read, lower-case, numbers spelled out (for the aligner).
          {a|b|c} lists alternative readings (e.g. "two sixty two" for 262).
  chunks  (caption index, first words of that clip). Caption indexes count the
          scene's self.caption(...) calls (and timeline captions) in order.
          "title" = played over the scene's chapter card.
"""

NARRATION = {
    # ------------------------------------------------------------- Lesson 1
    "L1_scene1": dict(scene="S1_WhatIsSound", text="""
        the fourier transform how a computer hears the notes hiding inside a sound
        before any maths let's talk about sound when a speaker vibrates it pushes and pulls on the air
        squeezing the air molecules together then letting them spread apart
        if we plot the air pressure along the way we get a wave
        when the speaker vibrates faster the pitch goes up that speed is called the frequency measured in hertz
        when it vibrates harder the sound gets louder that's the amplitude
        one steady wave like this is one pure note""",
        chunks=[("title", "the fourier transform how"), (0, "before any maths"), (1, "if we plot"),
                (2, "when the speaker vibrates faster"), (3, "when it vibrates harder"), (4, "one steady wave")]),
    "L1_scene2": dict(scene="S2_ChordIsASum", text="""
        here are three pure notes c e and g play them at the same moment and you get a chord
        at every instant the three waves simply add up but a microphone only records this one squiggle
        the notes are blended together pulling them back out is exactly what the fourier transform does""",
        chunks=[(0, "here are three"), (1, "play them at"), (2, "at every instant"),
                (3, "but a microphone"), (4, "pulling them back")]),
    "L1_scene3": dict(scene="S3_FrequencyDetector", text="""
        here's the trick we compare our squiggle with one pure test wave at a time
        we multiply the two together point by point where they agree we get green where they disagree red
        here they cancel out so the average is about zero
        we write that average down as a match score and slowly turn the dial to the next frequency
        at {two hundred and sixty two|two sixty two|two hundred sixty two} hertz the test wave lines up with the c note
        almost everything turns green and the score jumps just slightly off it cancels again
        keep sweeping and every note in the chord lights up as its own spike
        the height of each spike even tells you how loud that note is this chart is called the spectrum
        written in maths this multiply then average recipe is the fourier transform""",
        chunks=[(0, "here's the trick"), (1, "we multiply the"), (2, "where they agree"), (3, "we write that"),
                (4, "at two"), (5, "just slightly off"), (6, "keep sweeping and"), (7, "the height of"),
                (8, "written in maths")]),
    "L1_scene4": dict(scene="S4_CleaningARecording", text="""
        now let's put it to work here's a recording of one sung note a neat repeating shape
        mains electricity adds a fifty hertz hum so the whole wave rolls up and down
        the electronics add hiss that's the fuzz in time everything is tangled together
        but take the fourier transform and each sound sits in its own place
        so we draw an eq curve turn down the hum and the hiss and keep the note
        transform back and the noise is gone
        that's what the noise removal tools in studios phone calls and podcast apps do""",
        chunks=[(0, "now let's put"), (1, "mains electricity adds"), (2, "the electronics add"),
                (3, "in time everything"), (4, "but take the"), (5, "so we draw"), (6, "transform back and"),
                (7, "that's what the")]),
    "L1_scene5": dict(scene="S5_Compression", text="""
        fourier also makes music files small a sound file stores {over forty four thousand|over forty four thousand one hundred|forty four thousand} numbers every second
        but the spectrum shows the sound is mostly a few strong frequencies
        plus lots of tiny ones you'd barely notice so we keep only the big ones
        twelve numbers instead of eighty seven and the wave hardly changes
        push it too far though and you can hear the difference
        formats like m p three and a a c use a cousin of this idea
        plus a model of what our ears can't notice to make songs about ten times smaller""",
        chunks=[(0, "fourier also makes"), (1, "but the spectrum"), (2, "plus lots of"), (3, "so we keep"),
                (4, "twelve numbers instead"), (5, "push it too"), (6, "formats like m"), (7, "plus a model")]),
    "L1_scene6": dict(scene="S6_Recap", text="""
        so any sound is a sum of pure waves the fourier transform un mixes them
        and once a sound is split into frequencies fixing it is as easy as moving a slider""",
        chunks=[(0, "so any sound"), (1, "and once a")]),

    # ------------------------------------------------------------- Lesson 2
    "L2_scene1": dict(scene="M1_CleanVsDistorted", text="""
        the maths of metal why distortion power chords and speaker cabinets are all about fourier
        here's the classic metal chord an e five power chord on a clean electric guitar
        now the same chord through a high gain amp
        the fading ring became a thick wall of sound that just keeps going
        zoom in and you can see why the amp squashes the wave's peaks flat
        a squashed wave means new frequencies but to see them we first need one tool the fourier transform""",
        chunks=[("title", "the maths of"), (0, "here's the classic"), (1, "now the same"), (2, "the fading ring"),
                (3, "zoom in and"), (4, "a squashed wave")]),
    "L2_scene2": dict(scene="M2_FourierOfTheChord", text="""
        how does a computer know which notes are inside a sound
        take a tiny slice of our clean chord and a pure test wave at one frequency
        multiply them together point by point and take the average
        here the ups and downs cancel out so the score is about zero
        now slowly sweep the test frequency and write down every score
        at eighty two hertz the test wave lines up with the low e string
        the product stays mostly positive and the score spikes
        keep sweeping and every frequency hiding in the chord lights up
        there are the notes we played e b and the higher e plus harmonics at whole number multiples
        the loudest {three hundred and thirty|three thirty|three hundred thirty} hertz gets a harmonic from both e strings
        this recipe multiply by a test wave and then average is the fourier transform
        every spectrum in the rest of this video is made exactly this way""",
        chunks=[(0, "how does a"), (1, "take a tiny"), (2, "multiply them together"), (3, "now slowly sweep"),
                (4, "at eighty two"), (5, "keep sweeping and"), (6, "there are the"), (7, "the loudest"),
                (8, "this recipe multiply"), (9, "every spectrum in")]),
    "L2_scene3": dict(scene="M3_ClippingHarmonics", text="""
        feed one pure tone into an amp the low e at eighty two hertz its fourier transform is a single bar
        now turn up the gain the wave's peaks get squashed
        and new bars appear at three five and seven times the note these are harmonics
        an even squash makes only odd harmonics which sound buzzy
        but valves clip sooner on one side and that adds even harmonics which sound warmer
        so distortion isn't noise it stacks new notes right on top of yours""",
        chunks=[(0, "feed one pure"), (1, "now turn up"), (2, "and new bars"), (3, "an even squash"),
                (4, "but valves clip"), (5, "so distortion isn't")]),
    "L2_scene4": dict(scene="M4_PowerChords", text="""
        an e five power chord is really just two notes e at eighty two hertz
        and the fifth above it b at {one hundred and twenty three|a hundred and twenty three|one twenty three|one hundred twenty three}
        distortion also mixes the notes together creating new tones at their sums and differences
        draw a line at every multiple of forty one hertz the root's family
        every new tone lands on a line even {one hundred and twenty three|a hundred and twenty three|one twenty three|one hundred twenty three} minus eighty two
        which is forty one hertz a deep note an octave below the root
        so the chord fuses into one huge note now swap the b for g sharp the major third
        the new tones land between the lines they clash and beat mud
        that's why metal lives on power chords""",
        chunks=[(0, "an e five"), (1, "distortion also mixes"), (2, "draw a line"), (3, "every new tone"),
                (4, "so the chord"), (5, "now swap the"), (6, "the new tones"), (7, "that's why metal")]),
    "L2_scene5": dict(scene="M5_ScoopedMids", text="""
        here's the fourier transform of our distorted chord averaged how loud each band of frequencies is
        with bass on the left and treble on the right
        the famous scooped mids sound is just an eq curve boost the bass and treble and cut the middle
        it's the same fourier trick that removes hum used for style""",
        chunks=[(0, "here's the fourier"), (1, "with bass on"), (2, "the famous scooped"), (3, "it's the same")]),
    "L2_scene6": dict(scene="M6_CabSim", text="""
        straight out of the amp distortion is fizzy look at all that energy above five kilohertz
        a speaker cabinet works like a filter record a single click through it and you get its impulse response
        its fourier transform shows what the cabinet does to every frequency
        playing through the cab simply multiplies the two spectra
        that's how every amp sim plugin works transform multiply transform back""",
        chunks=[(0, "straight out of"), (1, "a speaker cabinet"), (2, "its fourier transform"),
                (3, "playing through the"), (4, "that's how every")]),
    "L2_scene7": dict(scene="M7_Recap", text="""
        the fourier transform splits any sound into pure waves distortion adds harmonics
        power chords keep them in the family and every tone knob reshapes the spectrum
        your amp has been doing fourier all along""",
        chunks=[(0, "the fourier transform"), (1, "your amp has")]),
}
