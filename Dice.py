import random

class Dice:
    def __init__(self,sides):
        self.sides = sides


    def roll(self):
        return random.randint(1, self.sides)

    def  __repr__(self):
        return f"d{self.sides}"



class SpecialDice(Dice):
    def __init__(self, faces: list[int],
                 ability_faces: dict[str, set | None]):
        self.faces = faces
        self.ability_faces = ability_faces
        self.effect  = list(ability_faces.keys())
        self.sides = len(faces)
    def roll(self):
        return random.choice(self.faces)

class Character:
    def __init__(self, name, index, max_health, dice_list,
                 num_atk_dice, num_def_dice):
        self.name = name
        self.index = index  # 1-based unique id
        self.max_health = max_health
        self.health = max_health
        self.dice_list = dice_list
        self.num_atk_dice = num_atk_dice
        self.num_def_dice = num_def_dice
        self.atk_bonus = 0
        self.def_bonus = 0
        self.max_atk_rerolls = 2
        self.max_def_rerolls = 0
        self.reroll_hp_cost = 0 #For Blade only
        self.max_sp_dice_roll = 2
        self.special_die=None
        self.poison_stacks = 0

    #track any ability when rolling
    def on_roll(self, stats):
        pass
    #track any ability when selecting
    def on_select(self, stats):
        pass

    def is_alive(self):
        return self.health > 0

    def take_damage(self, dmg):
        self.health = max(0, self.health - dmg)

class Stats:
    def __init__(self,Character1, Character2):
        self.Character1=Character1
        self.Character2=Character2
        self.atk_character = Character1
        self.original_atk_dice_list=Character1.dice_list
        self.atk_dice_list = self.original_atk_dice_list.copy()
        self.atk_dice_nums=[]
        self.atk_selected_nums = []

        self.def_character = Character2
        self.original_def_dice_list = Character2.dice_list
        self.def_dice_list = self.original_def_dice_list.copy()
        self.def_dice_nums=[]
        self.def_selected_nums = []
        #self.special_rolled_this_turn = False #reset to False when other character def and attack starts
        self.atk_rerolls = self.atk_character.max_atk_rerolls
        self.def_rerolls = self.def_character.max_def_rerolls
        self.atk_def_status="atk"
        self.turn=1


    def roll(self):
        if self.atk_def_status == "atk":
            self.atk_dice_nums = [dice.roll() for dice in self.atk_dice_list]
            self.atk_character.on_roll(self)
        elif self.atk_def_status == "def":
            self.def_dice_nums = [dice.roll() for dice in self.def_dice_list]
            self.def_character.on_roll(self)

    def roll_sp_dice(self):

        if self.atk_def_status == "atk":
            if self.atk_character.special_die == None:
                return
            self.atk_dice_list.append(self.atk_character.special_die)
            self.atk_dice_nums.append(self.atk_character.special_die.roll())
            self.atk_character.max_sp_dice_roll-=1
        elif self.atk_def_status == "def":
            if self.def_character.special_die is None:
                return
            self.def_dice_list.append(self.def_character.special_die)
            self.def_dice_nums.append(self.def_character.special_die.roll())
            self.def_character.max_sp_dice_roll -=1

    def reroll(self, indices: list[int]):
        if self.atk_def_status == "atk":
            for i in indices:
                self.atk_dice_nums[i] = self.atk_dice_list[i].roll()
            self.atk_rerolls -= 1
            #for Blade only
            self.atk_character.health -= self.atk_character.reroll_hp_cost
            self.atk_character.on_roll(self)

        elif self.atk_def_status == "def":
            for i in indices:
                self.def_dice_nums[i] = self.def_dice_list[i].roll()
            self.def_rerolls -= 1
            # for Blade only
            self.def_character.health -= self.def_character.reroll_hp_cost
            self.def_character.on_roll(self)

    def select(self, indices: list[int]):
        if self.atk_def_status == "atk":
            self.atk_selected_nums = [self.atk_dice_nums[i] for i in indices]
            self.atk_character.on_select(self)
        elif self.atk_def_status == "def":
            self.def_selected_nums = [self.def_dice_nums[i] for i in indices]
            self.def_character.on_select(self)

    def atk_2_def(self):
        self.atk_def_status="def"

    def atk_calculation(self):
        return sum(self.atk_selected_nums) + self.atk_character.atk_bonus

    def def_calculation(self):
        return sum(self.def_selected_nums) + self.def_character.def_bonus

    def calculate_damage(self):
        dmg = max(0, self.atk_calculation() - self.def_calculation())
        if isinstance(self.def_character, Kafka):
            if dmg > 0:
                self.atk_character.poison_stacks = max(0, self.atk_character.poison_stacks - 1)
        return dmg

    def end_of_turn(self):
        # poison tick on both characters
        for character in [self.atk_character, self.def_character]:
            if character.poison_stacks > 0:
                character.health -= character.poison_stacks
                character.poison_stacks = max(0, character.poison_stacks - 1)

    def swap_atk_def(self):
        self.atk_def_status="atk"
        self.atk_character, self.def_character = self.def_character, self.atk_character
        self.original_atk_dice_list, self.original_def_dice_list = self.original_def_dice_list, self.original_atk_dice_list
        self.atk_dice_list = self.original_atk_dice_list.copy()
        self.def_dice_list = self.original_def_dice_list.copy()
        self.atk_rerolls = self.atk_character.max_atk_rerolls
        self.def_rerolls = self.def_character.max_def_rerolls
        self.atk_character.atk_bonus = 0
        self.atk_character.def_bonus = 0
        self.def_character.atk_bonus = 0
        self.def_character.def_bonus = 0
        self.atk_dice_nums, self.def_dice_nums = [], []
        self.atk_selected_nums, self.def_selected_nums = [], []

    def next_turn(self):
        self.swap_atk_def()
        self.turn+=1





Blade = Character(
    name="Blade",
    index=1,
    max_health=49,
    dice_list=[Dice(8), Dice(8), Dice(6), Dice(6), Dice(6)],
    num_atk_dice=4,
    num_def_dice=2
)
Blade.max_atk_rerolls = 6
Blade.max_def_rerolls = 6
Blade.reroll_hp_cost = 2

class Trailblazer(Character):
    def __init__(self):
        super().__init__(
            name="Trailblazer",
            index=2,
            max_health=36,
            dice_list=[Dice(6), Dice(6), Dice(6), Dice(6), Dice(6)],
            num_atk_dice=3,
            num_def_dice=2
        )

    def on_roll(self, stats):
        if stats.atk_def_status == "atk":
            regular_nums = stats.atk_dice_nums[:len(self.dice_list)]
            if 6 in regular_nums:
                stats.atk_rerolls = min(stats.atk_rerolls + 1, self.max_atk_rerolls)

    def on_select(self, stats):
        if stats.atk_def_status == "atk":
            sixes = sum(1 for n in stats.atk_selected_nums if n == 6)
            stats.atk_character.atk_bonus += sixes * 2

class RuanMei(Character):
    def __init__(self):
        super().__init__(
            name="Ruan Mei",
            index=3,
            max_health=50,
            dice_list=[Dice(8), Dice(6), Dice(6), Dice(4), Dice(4)],
            num_atk_dice=2,
            num_def_dice=2
        )
        self.evolution = 0

    def is_consecutive(self, nums):
        sorted_nums = sorted(nums)
        return all(sorted_nums[i] + 1 == sorted_nums[i+1] for i in range(len(sorted_nums)-1))

    def on_select(self, stats):
        # TODO: sp dice should be included in consecutive check — come back later
        if self.is_consecutive(stats.atk_selected_nums if stats.atk_def_status == "atk" else stats.def_selected_nums):
            self.evolution = min(self.evolution + 1, 3)
        else:
            self.evolution = max(self.evolution - 1, 0)

        # update num dice for next phase
        self.num_atk_dice = min(2 + self.evolution, 5)
        self.num_def_dice = min(2 + self.evolution, 5)

class Himeko(Character):
    def __init__(self):
        super().__init__(
            name="Himeko",
            index=4,
            max_health=33,
            dice_list=[Dice(8), Dice(6), Dice(6), Dice(4), Dice(4)],
            num_atk_dice=3,
            num_def_dice=3
        )

    def is_consecutive(self, nums):
        sorted_nums = sorted(nums)
        return all(sorted_nums[i] + 1 == sorted_nums[i+1] for i in range(len(sorted_nums)-1))

    def is_identical(self, nums):
        return len(set(nums)) == 1

    def on_select(self, stats):
        if stats.atk_def_status == "atk":
            selected = stats.atk_selected_nums
            if self.is_consecutive(selected) or self.is_identical(selected):
                stats.atk_character.atk_bonus += 12

class Kafka(Character):
    def __init__(self):
        super().__init__(
            name="Kafka",
            index=5,
            max_health=30,
            dice_list=[Dice(6), Dice(6), Dice(6), Dice(4), Dice(4)],
            num_atk_dice=4,
            num_def_dice=3
        )

    def on_select(self, stats):
        if stats.atk_def_status == "atk":
            different_nums = len(set(stats.atk_selected_nums))
            stats.def_character.poison_stacks += different_nums

