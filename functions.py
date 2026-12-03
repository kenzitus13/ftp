def setFileUnit(filesize):
    unit = ""
    if filesize >= 1024**2:
        modifiedActualFileSize = filesize / 1024**2
        unit = "MB"
    elif filesize > 1024:
        modifiedActualFileSize = filesize / 1024
        unit = "KB"
    else:
        modifiedActualFileSize = filesize
        unit = "B"
    return modifiedActualFileSize, unit
    