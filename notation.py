def convW(notation):
    letters = {
        "a": 0,
        "b": 1,
        "c": 2,
        "d": 3,
        "e": 4,
        "f": 5,
        "g": 6,
        "h": 7,
    }
    if not isinstance(notation, str):
        return False
    notation = notation.strip().lower()
    if len(notation) != 2 or notation[0] not in letters or notation[1] not in "12345678":
        return False
    return 8 - int(notation[1]), letters[notation[0]]

def convB(notation):
    letters = {
        "h": 0,
        "g": 1,
        "f": 2,
        "e": 3,
        "d": 4,
        "c": 5,
        "b": 6,
        "a": 7,
    }
    if not isinstance(notation, str):
        return False
    notation = notation.strip().lower()
    if len(notation) != 2 or notation[0] not in letters or notation[1] not in "12345678":
        return False
    return int(notation[1]) - 1, letters[notation[0]]



def wb(p,newpos):
    if p == "w":
            result = convW(newpos)# x and  y = new x and y from the conversion function (converts chess coords to array coords)
    else:
            result = convB(newpos)
    return result

def parseMove(move, colour):
    if not isinstance(move, str):
        return False
    move = move.strip()
    if len(move) != 4:
        return False

    origin = wb(colour, move[:2])
    destination = wb(colour, move[2:])
    if origin is False or destination is False:
        return False
    return origin, destination

def listCopy(list1):
    out = []
    for x in range(len(list1)):
        temp = []
        for elem in list1[x]:
            temp.append(elem)
        out.append(temp)
    return out





