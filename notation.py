def convW(notation):
    letters = {
            "a" : 0,
            "b" : 1,
            "c" : 2,
            "d" : 3,
            "e" : 4,
            "f" : 5,
            "g" : 6,
            "h" : 7
        }
    if notation[0] in letters and 8 -int(notation[1]) < 8:
        xAxis = letters[notation[0].lower().strip()]
        yAxis = 8 - int(notation[1])
        return yAxis, xAxis
    else:
        return False

def convB(notation):
    letters = {
            "h" : 0,
            "g" : 1,
            "f" : 2,
            "e" : 3,
            "d" : 4,
            "c" : 5,
            "b" : 6,
            "a" : 7
        }
    if notation[0] in letters and 8 -int(notation[1]) < 8:
        xAxis = letters[notation[0].lower().strip()]
        yAxis = int(notation[1]) - 1
        return yAxis, xAxis
    else:
        return False



def wb(p,newpos):
    if p == "w":
            result = convW(newpos)# x and  y = new x and y from the conversion function (converts chess coords to array coords)
    else:
            result = convB(newpos)
    return result

def listCopy(list1):
    out = []
    for x in range(len(list1)):
        temp = []
        for elem in list1[x]:
            temp.append(elem)
        out.append(temp)
    return out





