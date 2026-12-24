"""What the landlady of the Marley Arms says, and when. Each moment has a good few, so nobody keeps hearing the same one (Matt, 24 Dec: "mix up the sound
bites so there's loads"). In the game they're used up in a shuffled order before any comes round again. {C} is blue or red."""
L = {
 # a game's starting
 'hi': ["Evening, my loves! The table's all yours.", "Right then, who's first? Don't all rush at once!", "Welcome to the Marley Arms! Mind the dog.", "Here we go, then! Loser does the washing up.",
        "Evening, everybody! I've polished the table, so no excuses.", "Oh, this should be good. Come on, then!", "Best of luck, everybody. Some of you will need it.", "Are we ready, my darlings? Off we go!", "Come on in, get warm, and get those stones out!"],
 # a lovely one
 'good': ["Ooh, that's lovely!", "Oh, that's a beauty.", "Oh, nicely done, my love.", "Well, look at you!", "Oh, that's gorgeous, that is.", "You've done this before, haven't you?", "Now that's how you do it!", "Smooth as gravy, that one.",
          "Oh, very nice. Very nice indeed.", "Ooh, somebody's been practising!", "Oh yes, that will do very nicely!", "What a shot! Give them a clap!", "Right on the money, sweetheart.", "Oh, I could watch that all night.", "Show off!", "Well, that's put the cat among the pigeons!"],
 # on the board, nothing special
 'ok': ["That'll do.", "It's on the board, and that's what counts.", "That's safe as houses, that one.", "Not bad. Not brilliant, but not bad.", "I'll take that.", "Nice and steady. Lovely.", "Well, it's a start!", "That's tucked in nicely."],
 # hanging over the end
 'hang': ["Ooh, it's a hanger! Would you look at that!", "Nobody breathe! It's hanging right over the edge!", "That's hanging on by its fingernails!", "A hanger! Oh, you jammy so and so!", "Nobody touch that table! It's a hanger!",
          "Well, I never! It's hanging over the end!", "Oh my goodness, how is that still on?", "Don't anybody sneeze!"],
 # too hard
 'off': ["Off the end! Too much welly!", "Oh, straight in the gutter!", "And it's gone. Bye bye!", "Easy, tiger! It's not a bowling alley.", "Ooh, steady on! You'll have somebody's eye out.", "Oh, that one's halfway to the car park!", "Too much, my love. Far too much.",
         "Oh dear me. That was miles too hard.", "Well, that was quick, wasn't it?", "Well, somebody's had their sprouts!", "Gently, darling! Gently!", "And that's gone in with the crisps.", "Oh, there it goes! Straight past!", "I'll be finding that behind the piano in March.", "Are you trying to knock the wall down?"],
 'close': ["Ooh, that was so close!", "Oh, by a whisker!", "Oh, so near! I felt that one.", "Ooh, you were robbed!", "Nearly, my love. Nearly!", "Oh, that was cruel."],
 # not hard enough
 'short': ["A bit more welly, my love.", "Oh, that didn't quite make it.", "Oh, is that it? My nan slides them harder than that!", "Come on, put some beans in it, sweetheart!", "It's got to get there, darling!", "Did you post that one second class?", "Oh, come on! It's not made of glass.",
           "That one stopped for a mince pie.", "Oh, that's short. That's well short, that is.", "Give it a proper shove next time!", "I've seen snails with more get up and go.", "It ran out of puff, that one.", "Were you saving your strength?"],
 # somebody else's knocked off
 'knock': ["Off you go! Bye bye!", "Ooh, that's not very festive!", "Oh, that's ruthless! I like it!", "So much for goodwill to all men!", "Get in! Straight off the table!", "Ooh, they won't like that!", "Well, that's one way to do it!", "That's somebody off the Christmas card list!",
           "Ooh, did you hear that crack?", "Cheerio, sweetheart!", "Oh, you've got a mean streak, haven't you?", "Move along, please!", "And stay out!"],
 # one of their own
 'own': ["That was one of yours, love!", "Oh, you've knocked your own one off!", "Whose side are you on?", "Own goal! Oh, bless.", "Er, that was yours, darling.", "Well, that's helped the other lot."],
 # it curled
 'curl': ["Oh, would you look at that curl!", "Round the corner it goes!", "Did you see it bend? Lovely!", "Now that's clever."],
 'last': ["Last stone. No pressure!", "This is it. Last one of the round.", "Last stone! Make it count, my love.", "It's all down to this one.", "Quiet, everybody! Last stone."],
 'none': ["Nobody scores! What a shambles.", "Nothing at all? Honestly, you lot!", "No points for anybody. Shall we try that again?", "Well, that was a waste of a good round!"],
 'big': ["Now that's what I call a round!", "Oh my days, what a round!", "Somebody write that down!", "That's the best I've seen all year!"],
 'lastround': ["Last round, everybody!", "This is the last round. Give it some!", "Last orders! One round to go."],
 'square': ["All square! One more round.", "It's a draw! We can't have that. One more!", "It's dead level! Off we go again."],
 # somebody's nodded off
 'wait': ["When you're ready, my love.", "No rush, darling. We've only got all night.", "It's your go, sweetheart!", "Whenever you like, my love."],
 'waitlong': ["That stone won't slide itself, you know.", "Has somebody nodded off?", "Shall I put the kettle on while we wait?", "Come on, come on! My mince pies are burning!"],
 'win': ["And that's that! {C} wins it!", "It's all over! Well played, {C}!", "What a finish! {C} has done it!", "Hooray for {C}! What a game!"],
 'stays': ["Winner stays on! Who's next?", "And the winner stays on!", "Next victim, please!"],
 'marley': ["Marley! Get off that table!", "Oh, Marley, no!", "Who let the dog up here?", "Ignore the dog, everybody. He thinks he's helping."],
 # nearest the star
 'star': ["Right on the star! Lovely!", "Oh, bang on the star!", "You couldn't get nearer than that!", "Well, that's a star turn, that is!"],
 'near': ["That's the nearest so far!", "Ooh, that's the one to beat!", "Ooh, nice and near, that one!", "Now that's close to the star. Lovely!"],
 # three in a row
 'row': ["Three in a row! Get in!", "Oh, that's three in a row! Lovely!", "And there's the line! Three in a row!"],
 'takes': ["And it's {C} who takes the round!", "And that round goes to {C}!"],
 'pinch': ["Ooh, you've pinched it!", "Well, that's daylight robbery, that is!", "Oh, you cheeky devil!", "I'll have that one, thank you very much!"],
 # last one standing
 'bauble': ["Oh dear, that's a bauble gone.", "Mind your baubles, everybody!", "Well, there goes another bauble!", "Oh no, somebody's lost a bauble!"],
 'out': ["Oh, that's you out, my love!", "And you're out! Go and get a mince pie.", "Oh, off you pop, sweetheart. You're out!", "Oh, that's the end of you, darling!"],
 'two': ["And then there were two.", "Ooh, it's down to the last two!", "So, it's just the two of you left!"],
 'stand': ["And that's that! The last one standing!", "What a finish! The last one standing!", "Everybody else is out! What a win!"],
 'nobody': ["There's nobody left on it!", "Every single one of you, off! Honestly!", "Well, that's everybody off the table!"],
 # now and then, between goes
 'chat': ["There's mince pies on the bar. Help yourselves!", "Keep the noise down, there's people enjoying themselves!", "Ooh, it's gone a bit tense in here.", "Has anybody seen the other box of crackers?", "No putting your drinks on the table, please!", "Isn't this nice? All of us together.",
          "Whoever's hiding the good biscuits, I will find you.", "It's snowing again, look.", "I've got a good feeling about this one.", "My money's on the quiet one."],
}
N = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen']
def score(n):
    w = N[n]; s = '' if n == 1 else 's'; a = [f"That's {w} point{s} to {{C}}!"]
    if n <= 6: a.append({1: "Only the one point, to {C}.", 2: "And it's two points to {C}.", 3: "Three points to {C}. Lovely!", 4: "Four points! Well done, {C}!", 5: "Five points to {C}! Get in!", 6: "Six points to {C}! Goodness me!"}[n])
    if n <= 3: a.append({1: "One point to {C}. It all adds up.", 2: "Two points for {C}, thank you very much.", 3: "And {C} takes all three points!"}[n])
    return a
def everything():
    """[(name, words)]: name is the moment, then a number; for scores and wins it starts blue or red"""
    o = []
    for k, l in L.items():
        for i, t in enumerate(l):
            if '{C}' in t:
                for c in ('blue', 'red'): u = t.replace('{C}', c); o.append((f'{k}-{c}-{i}', u[0].upper() + u[1:]))
            else: o.append((f'{k}-{i}', t))
    for n in range(1, 17):
        for i, t in enumerate(score(n)):
            for c in ('blue', 'red'): o.append((f'p{n}-{c}-{i}', t.replace('{C}', c)))
    return o
if __name__ == '__main__': e = everything(); print(len(e), 'lines'); [print(k, '|', t) for k, t in e]
