import tkinter as tk
from tkinter.filedialog import asksaveasfilename
from tkinter.filedialog import askopenfilename
from random import randint
import datetime
import time
import glob
from os import remove as fileDelete
from os import path, getcwd, chdir, rename, makedirs
import threading
#from urllib.request import urlopen



root = tk.Tk()

CWD = getcwd()
DIR_RESOURCES = CWD + "/resources/"
DIR_NOTES = CWD + "/notes/"
DIR_SNIPS = CWD + "/snips/"
PREFERENCES_FILENAME = DIR_RESOURCES + "yas_preferences.config"
DIR_LOG_NOTE = CWD + "/resources/"
LOG_NOTE_NAME = "yas.log"
LOGGING_OUTPUT = DIR_LOG_NOTE + LOG_NOTE_NAME
INSERT_HTTPS = "https://"

FIRST_NOTE_TEXT = "Welcome to YAS Notes!\n(This note has been created because there were no notes detected in the notes folder.)\nYAS Notes is Yet Another Sticky notes app.\nIt was writen with simplicity in mind, however, if you right-click in a note body, you will find a pop-up menu with a bunch of options.\nOne of these options is SNIPS. If you save a note as a snip file in the snips folder, the contents will be available in the snips pop-up menu next time YAS Notes reloads.\n\nEnjoy!"
FIRST_SNIPS = ["divider-scissors.snp", "---8<------8<------8<------8<------8<------8<------8<---", 
               "divider-dashes.snp", "-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=",
               "tick.snp", "✓",
               "star.snp", "★"]

showAddressBar = -1
showEvalBar = -1
showButtonsBar = -1

noteTypes = [
("YAS Note", "*.yas"),
("YAS Snip", "*.snp"),
("Plain Text", "*.txt"),
("Plain Text", "*.text"),
("Bash Script", "*.sh"),
("Web Page", "*.html"),
("Style Sheet", "*.css"),
("Markdown", "*.md"),
("Other file type", "*.*")
]

colourList = [["yellow", "hotpink", "red", "orange", "fuchsia", "green1", "MediumPurple1"], 
              ["olive", "bisque", "burlywood1", "coral3", "cornsilk3", "dark goldenrod", "DarkOrange", "brown", "peru", "DarkOliveGreen4", "medium violet red"], 
              ["DarkSlateGray2", "DarkSlateGray3", "DarkSlateGray4", "DarkSeaGreen2", "DarkSeaGreen3", "DarkSeaGreen4", "DeepSkyBlue2", "DeepSkyBlue3"],
              ["orange", "gold", "moccasin", "tomato", "chocolate", "MediumOrchid", "DeepSkyBlue", "firebrick3"]
              ]

colourListFG = ["black", "chocolate", "darkgrey", "grey", "lightgrey", "white", "brown", "orange", "red", "blue", "green", "purple", "goldenrod", "dark goldenrod"]

# colourListPickerTheme = randint(0, 2)
# colourListPicker = randint(0, len(colourList[colourListPickerTheme])-1)
colourListPickerTheme = 2
colourListPicker = "DarkSeaGreen2"

# bgColour = colourList[colourListPickerTheme][colourListPicker]
bgColour = "DarkSeaGreen2"
bgColourTitle = "grey95"
bgColourButtonActive = "grey94"
fgColour = "black"
note = [] # List of note objects
noteSN = 0 # Number of notes created and not cloesed or destroyed
timeStamp = datetime.datetime.now()

SCREENX = root.winfo_screenwidth()
SCREENY = root.winfo_screenheight()
screenxHalf = SCREENX / 2
screenyHalf = SCREENY / 2

SAVETIMER = 60

fontSizeNote = 12
fontSizeTitle = 8
fontPropertiesNoteFamily = "Oriya Sangam MN"
fontPropertiesTitleFamily = "Arial"
fontPropertiesTitleStyle = "bold"
fontPropertiesNoteStyle = ""


### Class ###
class StickyApp(tk.Toplevel):
    def __init__(self, master): 
        super().__init__(master)
        global note
        global noteSN
        global timeStamp

        self.evalVar = tk.StringVar()
        self.evalFirstKeyPress = True

        noteSN += 1 # note counter
        note.append(self) # note object stack

        fontPropertiesNote = (fontPropertiesNoteFamily, fontSizeNote, fontPropertiesNoteStyle)
        fontPropertiesTitle = (fontPropertiesTitleFamily, fontSizeTitle, fontPropertiesTitleStyle)
        

        # Window title, colour and geometry
        timeStamp = datetime.datetime.now()
        self.title(timeStamp.strftime("%a %Y %b %d %H:%M:%S") + ".yas")
        printLog("Note title:", self.title())

        self.configure(background=bgColour)
        self.minsize(300, 200)
        self.maxsize(1200, 800)
        sizex = 350
        sizey = 250
        posx = int(screenxHalf - sizex + randint(0, 150))
        posy = int(screenyHalf - sizey + randint(0, 100))
        stickyGeometry = str(sizex)+"x"+str(sizey)+"+"+str(posx)+"+"+str(posy)
        self.geometry(stickyGeometry) # Size + position

        # Main Frame
        self.mainframe = tk.Frame(self, bg="white", relief='flat', highlightbackground="grey85", highlightthickness=2)
        self.mainframe.pack(fill = "both", expand = True)

        if showAddressBar == 1:
            # Browser bar
            self.browserbar = tk.Frame(self.mainframe, bg="white", relief='flat', highlightbackground="grey85", highlightthickness=2)
            self.browserbar.pack(fill="x", expand=True, side="top")

            self.addressWindow = tk.Entry(self.browserbar, bg="white", font=fontPropertiesTitle)
            self.addressWindow.pack(side='left', fill='x', expand=True)

            self.newbutton = tk.Button(self.browserbar, text='Go', bg=bgColour, cursor='hand2', font=fontPropertiesTitle)
            self.newbutton.pack(side="right", fill="none", expand=False, anchor = "ne")
            self.newbutton.bind('<Button-1>', self.noteBrowse)
        
        if showEvalBar == 1:
            # Eval bar
            self.evalbar = tk.Frame(self.mainframe, bg="white", relief='flat', highlightbackground="grey85", highlightthickness=2)
            self.evalbar.pack(fill="x", expand=False, side="top")
            self.evalWindow = tk.Entry(self.evalbar, textvariable = self.evalVar, bg="white", font=fontPropertiesTitle)
            self.evalWindow.pack(side='left', fill='x', expand=True)
            self.evalWindow.bind("<KeyPress>", self.evalKeyPress)
            self.evalWindow.bind('<Return>', self.noteEval)

            self.newbutton = tk.Button(self.evalbar, text='Eval', bg=bgColour, cursor='hand2', font=fontPropertiesTitle)
            self.newbutton.pack(side="right", fill="none", expand=False, anchor = "ne")
            self.newbutton.bind('<Button-1>', self.noteEval)

        if showButtonsBar == 1:
            # Titlebar
            self.titlebar = tk.Frame(self.mainframe, bg=bgColourTitle, relief='flat', highlightbackground="grey85", highlightthickness=2)
            self.titlebar.pack(fill="x", expand=False, side="top")

            # Note buttons
            self.newbutton = tk.Button(self.titlebar, text='New Note', bg=bgColour, cursor='hand2', font=fontPropertiesTitle)
            self.newbutton.pack(side="left", fill="x", expand=True)
            self.newbutton.bind('<Button-1>', self.newNoteInter)
            self.newbutton = tk.Button(self.titlebar, text="Rename", bg=bgColour, cursor="hand2", font = fontPropertiesTitle)
            self.newbutton.pack(side="left", fill="x", expand=True) 
            self.newbutton.bind("<Button-1>", self.renameNote)
            self.newbutton = tk.Button(self.titlebar, text='Save Note', bg=bgColour, cursor='hand2', font=fontPropertiesTitle)
            self.newbutton.pack(side="left", fill="x", expand = True)
            self.newbutton.bind('<Button-1>', self.saveNote)
            self.newbutton = tk.Button(self.titlebar, text='Delete', bg=bgColour, cursor='hand2', font=fontPropertiesTitle)
            self.newbutton.pack(side="left", fill="x", expand = True)
            self.newbutton.bind('<Button-1>', self.delNote)

        # Note main text widget
        self.textWindow = tk.Text(self.mainframe, width = 1, fg = fgColour, bg=bgColour, font=fontPropertiesNote)
        self.textWindow.pack(side='top',fill='both',expand=True)
        self.textWindow.bind("<Button-3>", self.displayRightMenu)
        self.textWindow.bind('<Control-s>', self.keyPressCTRL_S)
        self.textWindow.bind('<Control-n>', self.keyPressCTRL_N)
        self.textWindow.bind('<Control-r>', self.keyPressCTRL_R)
        self.textWindow.bind('<Control-c>', self.keyPressCTRL_C)
        self.textWindow.bind('<Control-x>', self.keyPressCTRL_X)
        self.textWindow.bind('<Control-h>', self.keyPressCTRL_H)
        self.textWindow.bind('<Control-w>', self.keyPressCTRL_W)
        self.textWindow.bind('<Shift-Up>', self.keyPressCTRL_PLUS)
        self.textWindow.bind('<Shift-Down>', self.keyPressCTRL_MINUS)
        self.textWindow.bind('<Control-m>', self.displaySnipsMenu)

        # Right-click popup menu
        self.popupMenu = tk.Menu(self.textWindow, tearoff = 0)
        self.colourCascade = tk.Menu(self.textWindow, tearoff = 0)
        self.fontColourCascade = tk.Menu(self.textWindow, tearoff = 0)
        self.snips = tk.Menu(self.textWindow, tearoff = 0)
        self.fontOptions = tk.Menu(self.textWindow, tearoff = 0)
        self.fontSizeCascade = tk.Menu(self.textWindow, tearoff = 0)

        self.bgColourNeonCascade = tk.Menu(self.textWindow, tearoff = 0)
        self.bgColourAutumnCascade = tk.Menu(self.textWindow, tearoff = 0)
        self.bgColourSummerCascade = tk.Menu(self.textWindow, tearoff = 0)
        self.bgColourOceanCascade = tk.Menu(self.textWindow, tearoff = 0)

        self.popupMenu.add_command(label = "New Note", command=lambda:self.newNoteInter(None))
        self.popupMenu.add_command(label = "Open Note", command=lambda:openSpecifiedNote())
        self.popupMenu.add_command(label = "Save Note", command=lambda:self.saveNote(None))
        self.popupMenu.add_command(label = "Close Note", command=lambda:self.closeNote(None))
        self.popupMenu.add_command(label = "Raise Notes", command=lambda:raiseNotes())
        self.popupMenu.add_command(label = "Reload Notes", command=lambda:reloadNotes())
        #self.popupMenu.add_command(label = "Delete Note", command=lambda:self.delNote(None))
        self.popupMenu.add_separator()
        self.popupMenu.add_cascade(label = "Font Size", menu=self.fontSizeCascade)
        self.popupMenu.add_cascade(label = "Font Type", menu=self.fontOptions)
        self.popupMenu.add_cascade(label = "Font Colour", menu=self.fontColourCascade)
        #self.fontOptions.add_command(label = "Arial", command=lambda: self.chooseFontFamily(None, "Arial")) # left for reference
        self.popupMenu.add_cascade(label = "Colour Theme", menu=self.colourCascade)
        self.colourCascade.add_cascade(label = "Neon", menu=self.bgColourNeonCascade)
        self.colourCascade.add_cascade(label = "Autumn", menu=self.bgColourAutumnCascade)
        self.colourCascade.add_cascade(label = "Ocean", menu=self.bgColourOceanCascade)
        self.colourCascade.add_cascade(label = "Summer", menu=self.bgColourSummerCascade)
        self.popupMenu.add_cascade(label = "YAS Snips", menu=self.snips)
        self.popupMenu.add_separator()
        self.popupMenu.add_command(label = "Show/Hide Buttons", command=lambda: self.showHideButtons(None))
        self.popupMenu.add_command(label = "Show/Hide Eval Bar", command=lambda: self. showHideEval(None))
        self.popupMenu.add_separator()
        self.popupMenu.add_command(label = "Quit Notes", command=lambda:quitNotes())

        # Menu items

        def createbgColourNeonMenu(bgColourName):
            self.bgColourNeonCascade.add_command(label = bgColourName, command=lambda: self.changebgColour(None, bgColourName))
        def createbgColourAutumnMenu(bgColourName):
            self.bgColourAutumnCascade.add_command(label = bgColourName, command=lambda: self.changebgColour(None, bgColourName))
        def createbgColourSummerMenu(bgColourName):
            self.bgColourSummerCascade.add_command(label = bgColourName, command=lambda: self.changebgColour(None, bgColourName))
        def createbgColourOceanMenu(bgColourName):
            self.bgColourOceanCascade.add_command(label = bgColourName, command=lambda: self.changebgColour(None, bgColourName))

        def bgColourMenu():    
            for menuItem in colourList[0]:
                createbgColourNeonMenu(menuItem)
            for menuItem in colourList[1]:
                createbgColourAutumnMenu(menuItem)
            for menuItem in colourList[2]:
                createbgColourOceanMenu(menuItem)
            for menuItem in colourList[3]:
                createbgColourSummerMenu(menuItem)
        bgColourMenu()


        def createFontColourMenu(fontColour):
            self.fontColourCascade.add_command(label = fontColour, command=lambda: self.changeFontColour(None, fontColour))

        def fontColourMenu():    
            for menuItem in colourListFG:
                createFontColourMenu(menuItem)
        fontColourMenu()


        def createFontSizeMenu(size=12):
            self.fontSizeCascade.add_command(label = size, command=lambda: self.changeFontSize(None, size))

        def fontSizeMenu():    
            for menuItem in range(6, 23):
                createFontSizeMenu(menuItem)
        fontSizeMenu()

        # Create snip menu from *.snp files
        def createSnipsMenu(index):
            chdir(DIR_SNIPS)
            filesToLoad = glob.glob("*.snp")
            menuItem = filesToLoad[index]
            self.snips.add_command(label = menuItem, command=lambda: self.insertSnip(None, menuItem))

        def refreshMenu():
            printLog("Refreshing snips menu using", DIR_SNIPS)
            chdir(DIR_SNIPS)
            filesToLoad = glob.glob("*.snp")
            for menuItem in range(len(filesToLoad)):
                createSnipsMenu(menuItem)
        refreshMenu()

        def createFontMenuItem(fontName):
            self.fontOptions.add_command(label = fontName, command=lambda: self.chooseFontFamily(None, fontName))

        def loadFontMenu():
            fontList = [
                        "Modern",
                        "Oriya Sangam MN",
                        "Arial",
                        "Arial Black",
                        "Silom",
                        "SignPainter",
                        "Rockwell",
                        "AppleGothic",
                        "Big Caslon",
                        "Bodoni 72",
                        "Bodoni Ornaments",
                        "Bradley Hand",
                        "IDAutomationHC39M",
                        "Noteworthy",
                        "Oriya Sangam MN",
                        "PT Mono",
                        "Phosphate",
                        "Shree Devanagari 714"
                        ]
            for menuItem in fontList:
                createFontMenuItem(menuItem)
        loadFontMenu()
        
        ######
    
    def showHideButtons(self, event):
        global showButtonsBar
        showButtonsBar = showButtonsBar * -1
        reloadNotes()

    def showHideEval(self, event):
        global showEvalBar
        showEvalBar = showEvalBar * -1
        reloadNotes()

    def evalKeyPress(self, event):
        if self.evalFirstKeyPress == True:
            self.evalVar.set("")
        self.evalFirstKeyPress = False

    def noteEval(self, event):
        lineToEvaluate = self.evalWindow.get()
        if lineToEvaluate == "":
            self.evalVar.set("Error")
            self.evalFirstKeyPress = True
        else:
            # evalResult = eval(lineToEvaluate)
            evalResult = self.noteEvalHelper(lineToEvaluate)
            self.evalVar.set(evalResult)
            self.evalFirstKeyPress = True

    def noteEval_StringBreaker(self, stringToBreak):
        termString = ""
        termList = []
        operatorList = []
        indexOp = 0
        for digit in stringToBreak:
            if digit.isdigit() == True: # If number
                termString += digit # append to term
            else:                       # Not number
                termList.append(termString) # If next term, build list of term
                termString = ""             # clear termString
                operatorList.append(digit) # build list of operators
                indexOp += 1            # next operator

        termList.append(termString) # Add final list of term
        return(termList, operatorList)

    def noteEvalTerms(self, terms, operators):
        index = 0
        term1 = 0
        result = int(terms[0])

        for operator in operators:
            index += 1
            term1 = int(terms[index])
            #print("index:", index, "result:", result, "operator:", operator, "term1", term1)
            match operator:
                case "+": result += term1
                case "-": result -= term1
                case "*": result = result * term1
                case "/": result = result / term1
                case "%": result = term1 / 100 * result
        return(result)

    def noteEvalHelper(self, stringToBreak):
        terms, operators = self.noteEval_StringBreaker(stringToBreak)
        return(self.noteEvalTerms(terms, operators))

    '''
    # Crashes app when page is too large.
    def noteBrowse(self, event):
        bodyLine = False
        browseURL = self.addressWindow.get()
        # if first few chars are not http:// or https://, add "https://"
        if browseURL[:7].lower != "http://" or browseURL[:8].lower != "https://":
            newBrowseURL = INSERT_HTTPS + browseURL
        
        webPage = urlopen(newBrowseURL)
        for line in webPage:
            line = line.decode('utf-8')
            if '<title>' in line:
                self.textWindow.insert("end", line)
            if '<body>' in line:
                bodyLine = True
            if '</body>' in line:
                bodyLine = False
            if bodyLine == True:
                self.textWindow.insert("end", line)
    '''
    def changebgColour(self, event, bgColourName):
        global bgColour
        bgColour = bgColourName
        printLog("BG colour changed to", bgColour)
        reloadNotes()

    def changeFontColour(self, event, newFontColour):
        global fgColour
        fgColour = newFontColour
        printLog("Font colour changed to", fgColour)
        reloadNotes()

    def changeFontSize(self, event, newFontSize):
        global fontSizeNote
        fontSizeNote = newFontSize
        printLog("Font size changed to", str(fontSizeNote))
        reloadNotes()

    def chooseFontFamily(self, event, fontFamily):
        global fontPropertiesNoteFamily
        fontPropertiesNoteFamily = fontFamily
        printLog("Notes font changed to", fontFamily)
        reloadNotes()

    def insertSnip(self, event, snipName):
        printLog("Inserting snip", snipName)
        # Open snip file (*.snp)
        chdir(DIR_SNIPS)
        fileToOpen = snipName
        file = open(fileToOpen, "r")
        # Read snip content after first line
        content = file.readlines()
        firstLine = True # First line for geometry of note
        for line in content:
            if firstLine == True:
                firstLine = False
            else:
                self.textWindow.insert("current", line)
        file.close()

    def chooseColourTheme(self, event, colourChoice):
        global colourListPickerTheme
        colourListPickerTheme = colourChoice
        printLog("Changing colour theme to", str(colourChoice))
        printLog("Reloading notes...")
        reloadNotes()

    def displayRightMenu(self, event):
        self.popupMenu.tk_popup(event.x_root, event.y_root)
    
    def displaySnipsMenu(self, event):
        self.snips.tk_popup(event.x_root, event.y_root)

    '''
    def colourSelection(self):
        global bgColour
        global colourListPicker
        #bgColour = colourList[colourListPickerTheme][randint(0, len(colourList[colourListPickerTheme])-1)]
        colourListPicker += 1
        if colourListPicker > len(colourList[colourListPickerTheme])-1:
            colourListPicker = 0
        bgColour = colourList[colourListPickerTheme][colourListPicker]
    '''

    def saveNote(self, event, newName = ""):
        if newName != "":
            self.title(newName)
        
        noteFileExt = self.title().rsplit(".", 1)[1]

        printLog("saveNote() detects file extension as:" + noteFileExt)

        match noteFileExt: 
            case "snp": # Is this a snip note?
                chdir(DIR_SNIPS)
                printLog("saveNote() changed directory to", DIR_SNIPS)
            case "log":
                chdir(DIR_LOG_NOTE)
                printLog("saveNote() changed directory to", DIR_LOG_NOTE)
            case "yas":
                chdir(DIR_NOTES)
                printLog("saveNote() changed directory to", DIR_NOTES)

        file = open(self.title(), "w")
        file.write(self.winfo_geometry())
        file.write("\n")
        file.write(self.textWindow.get("1.0", "end-1c")) # Note content
        file.close()
        printLog(self.title(), "saved.")

    def delNote(self, event):
       global noteSN
       chdir(DIR_NOTES)
       noteDeleted = self.title()
       fileDelete(self.title())
       note.remove(self)
       noteSN -= 1
       self.destroy()
       printLog(noteDeleted, "deleted.")

       if noteSN < 1:
            root.destroy()
            quit()

    def keyPressCTRL_PLUS(self, event=None):
        global fontSizeNote
        fontSizeNote += 1
        reloadNotes()

    def keyPressCTRL_MINUS(self, event=None):
        global fontSizeNote
        fontSizeNote -= 1
        reloadNotes()

    def keyPressCTRL_S(self, event=None):
        self.saveNote(None)
    
    def keyPressCTRL_N(self, event=None):
        self.newNoteInter(None)
    
    def keyPressCTRL_R(self, event=None):
        raiseNotes()

    def keyPressCTRL_C(self, event=None):
        self.insertSnip(None, "checkbox-not ticked.snp")

    def keyPressCTRL_X(self, event=None):
        self.insertSnip(None, "checkbox-ticked.snp")

    def keyPressCTRL_H(self, event=None):
        self.insertSnip(None, "https.snp")

    def keyPressCTRL_W(self, event=None):
        self.insertSnip(None, "www.snp")

    def closeNote(self, event):
        global noteSN
        self.saveNote(None)
        note.remove(self)
        noteSN -= 1
        printLog("Withdrawing note" + self.title(), "- Notes still open:" + str(noteSN))
        self.withdraw()

    def newNoteInter(self, event): # Created purely to save existing note before creating new note
        self.saveNote(None)
        newNote()

    def renameNote(self, event):
        global noteSN
        oldName = self.title()
        newName = asksaveasfilename(filetypes=noteTypes, defaultextension="yas")
        newNameShort = newName.rsplit("/", 1)
        self.saveNote(None) # Save current note
        self.closeNote(None) # Close current note
        rename(oldName, newNameShort[1])
        openNote(newNameShort[1]) # Opening new note creates new object with new name
        printLog("Old name:" + oldName + "-> New name:" + newNameShort[1])


######

def raiseNotes():
    for noteToRaise in note:
        noteToRaise.lift()

def newNote(): 
    stickyNote = StickyApp(root) # Create note
    stickyNote.saveNote(None) # Save note
    return(stickyNote())
    #stickyNote.colourSelection()
    
def openNote(noteName):
    if noteName.rsplit(".", 1)[1] == "snp":
        chdir(DIR_SNIPS)
    else:
        chdir(DIR_NOTES)
    printLog("Opening file", noteName)
    file = open(noteName,"r")
    content = file.readlines()
    stickyNote = StickyApp(root)
    stickyNote.title(noteName)

    firstLine = True # First line for geometry of note
    noteSavedGeometry = ""
    for line in content:
        if firstLine == True:
            firstLine = False
            noteSavedGeometry = line.strip()
        else:
            stickyNote.textWindow.insert("end", line)
    file.close()
    stickyNote.geometry(noteSavedGeometry)
    #stickyNote.colourSelection()

def loadNotes():
    chdir(DIR_NOTES)
    filesToLoad = glob.glob("*.yas")
    index = 0
    content = ""
    printLog("Loading all notes...")
    
    if len(filesToLoad) < 1: # No notes found
        printLog("No notes found. Creating note.")
        stickyNote = StickyApp(root) # Create first note
        stickyNote.textWindow.insert("1.0", FIRST_NOTE_TEXT)
        stickyNote.saveNote(None)
        createFirstSnips()
        reloadNotes()
    else: # If notes do exist...
        for notes in filesToLoad:
            printLog("Loading all notes from " + DIR_NOTES, str(notes))
            chdir(DIR_NOTES)
            printLog("Current directory:", getcwd())
            file = open(notes,"r")
            content = file.readlines()
            #newNameShort = note.rsplit("/", 1) # Naming issue!
            stickyNote = StickyApp(root)
            stickyNote.title(filesToLoad[index]) 
            #stickyNote.title(newNameShort)
            firstLine = True # First line for geometry of note
            noteSavedGeometry = ""
            for line in content:
                if firstLine == True:
                    firstLine = False
                    noteSavedGeometry = line.strip()
                else:
                    stickyNote.textWindow.insert("end", line)
            file.close()
            stickyNote.geometry(noteSavedGeometry)
            index += 1
            #stickyNote.colourSelection()
        printLog(str(index), "notes loaded.")
        printLog(str(notes))

def saveAllNotes(saveTimer = SAVETIMER):
    time.sleep(saveTimer)
    chdir(DIR_NOTES)
    filesToSave = glob.glob("*.yas")
    printLog("Saving all notes...")
    for i in range(len(filesToSave)):
        note[i].saveNote(None) 
    printLog("All notes saved.")
    saveAllNotes()

def startSaveTimer():
    # Change to https://sqlpey.com/python/top-7-effective-methods-to-execute-periodic-actions-in-python/#method-6-using-the-timer-class-for-periodic-execution
    saveTimerThread = threading.Thread(target = saveAllNotes)
    saveTimerThread.daemon = True
    saveTimerThread.start()

def reloadNotes():
    index = 0
    printLog("Closing all notes...")
    for i in range(len(note)-1,-1,-1): # Reverse order to avoid Python list reconfiguration
        note[i].closeNote(None)
        index += 1
    printLog(str(index), "notes closed.")
    printLog("Note objects left active:", str(note)) # FIX: Shouldn't this be 'notes'?
    loadNotes()


def quitNotes():
    for notes in note:
        notes.saveNote(None)
    savePreferences(PREFERENCES_FILENAME)
    quit()

def loadPreferences(PREFERENCES_FILENAME):
    global colourListPickerTheme
    global bgColour
    global fgColour
    global fontPropertiesNoteFamily
    global fontSizeNote
    global showButtonsBar
    global showEvalBar

    printLog("Loading preferences from", PREFERENCES_FILENAME)
    if path.exists(PREFERENCES_FILENAME):
        file = open(PREFERENCES_FILENAME, "r")
        content = file.readlines()
        colourListPickerTheme = int(content[0])
        printLog("Theme:", str(colourListPickerTheme))
        bgColour = content[1].strip()
        fontPropertiesNoteFamily = content[2].strip() # Strip whitespace
        printLog("Font family:", fontPropertiesNoteFamily)
        fontSizeNote = int(content[3])
        printLog("Font size:", str(fontSizeNote))
        fgColour = content[4].strip()
        printLog("Font colour set to", fgColour)
        showButtonsBar = int(content[5])
        printLog("showButtonsBar set to", str(showButtonsBar))
        showEvalBar = int(content[6])
        printLog("showEvalBar set to", str(showEvalBar))
    else:
        savePreferences(PREFERENCES_FILENAME)

def savePreferences(PREFERENCES_FILENAME):
    file = open(PREFERENCES_FILENAME,"w")
    file.writelines(str(colourListPickerTheme))
    file.writelines("\n")
    file.writelines(bgColour.strip())
    file.writelines("\n")
    file.writelines(fontPropertiesNoteFamily.strip()) # Strip whitespace
    file.writelines("\n")
    file.writelines(str(fontSizeNote))
    file.writelines("\n")
    file.writelines(fgColour.strip())
    file.writelines("\n")
    file.writelines(str(showButtonsBar))
    file.writelines("\n")
    file.writelines(str(showEvalBar))
    file.writelines("\n")
    file.close()
    printLog("Preferences saved to", PREFERENCES_FILENAME) 

def openSpecifiedNote():
        noteName = askopenfilename(filetypes=noteTypes, defaultextension="yas")
        openNote(noteName)
        printLog(noteName, "loaded.")

def printLog(logItem1 = "", logItem2 = "", logLevel = "0", newline = "\n", logFile = LOGGING_OUTPUT, errorLevel = "0"):
    timeStamp = datetime.datetime.now()
    stringToLog = timeStamp.strftime("%a %Y %b %d %H:%M:%S") + " - " + logItem1 + " " + logItem2 + ", " + " log level: " + logLevel + " Error level: " + errorLevel + newline
    file = open(logFile, "a")
    file.writelines(stringToLog)
    file.close()

def setupLogging(logFile = LOGGING_OUTPUT):
    # if log file doesn't exist...
    if path.exists(logFile):
        pass
    else:
        file = open(logFile, "w")
        timeStamp = datetime.datetime.now()
        file.write(timeStamp.strftime("%a %Y %b %d %H:%M:%S") + " - File created.\n---\n")
        file.close()

def checkPaths():
    # If notes, resources and snips 
    # directories don't exist
    # create them
    if path.exists(DIR_NOTES) == False:
        makedirs(DIR_NOTES)
    if path.exists(DIR_SNIPS) == False:
        makedirs(DIR_SNIPS)
    if path.exists(DIR_RESOURCES) == False:
        makedirs(DIR_RESOURCES)

def createFirstSnips():
    for snip in range(0, len(FIRST_SNIPS), 2):
        stickyNote = StickyApp(root) # Create note
        stickyNote.saveNote(None) # Save note
        stickyNote.textWindow.insert("1.0", FIRST_SNIPS[snip+1])
        stickyNote.saveNote(None, FIRST_SNIPS[snip])
        stickyNote.closeNote(None)
####

checkPaths()
setupLogging()
printLog("\n\nYAS Notes started!")
loadPreferences(PREFERENCES_FILENAME)
root.withdraw() # Hide root window
loadNotes()
raiseNotes()
startSaveTimer()
root.mainloop()