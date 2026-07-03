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
from decimal import Decimal
import re
from math import sqrt, ceil

root = tk.Tk()

BASE_DIR = getcwd() + "/"
dir_context ="default" # To keep track of note directory context
DIR_RESOURCES = BASE_DIR + dir_context + "/resources/"
DIR_NOTES =  BASE_DIR + dir_context + "/notes/"
DIR_SNIPS =  BASE_DIR + dir_context + "/snips/"
DIR_LOG_NOTE =  BASE_DIR + dir_context + "/resources/"
PREFERENCES_FILENAME = DIR_RESOURCES + "yas_preferences.config"
PREFERENCES_GLOBAL_FILENAME = "yas_globals.config"
LOG_NOTE_NAME = "yas.log"
LOGGING_OUTPUT = DIR_LOG_NOTE + LOG_NOTE_NAME
INSERT_HTTPS = "https://"
DIALOGUE_TIMER = 2500 # Timer for self-destruct dialogue windows in ms

OFFSET_TOP, OFFSET_BOTTOM = 22, 44
BUFFER_HEIGHT = OFFSET_TOP + OFFSET_TOP
SCREENX = root.winfo_screenwidth()
SCREENY = root.winfo_screenheight() - BUFFER_HEIGHT
screenxHalf = SCREENX / 2
screenyHalf = SCREENY / 2
MIN_X = 250
MIN_Y = 150

BUTTON_PAD_X = 0
BUTTON_PAD_Y = 0
BUTTON_IPAD_X = 0
BUTTON_IPAD_Y = 0

FIRST_NOTE_TEXT =   "600x700+"+str(int(screenxHalf)-400)+"+0", \
                    "\nWelcome to YAS Notes!", \
                    "\n\nYAS Notes is Yet Another Sticky notes app.", \
                    "\n\nIt was writen with simplicity  and utility in mind, however, if you right-click in a note body,", \
                    " you will find a pop-up menu with a bunch of options.", \
                    "\n\nOne of these options is SNIPS. If you save a note as a snip file in the snips folder,", \
                    " the contents will be available in the snips pop-up menu next time YAS Notes reloads.", \
                    " A few snips have been created for you to try.", \
                    "\n\nThere are also some keyboard shortcuts:", \
                    "\n  CTRL + N creates a new note", \
                    "\n  CTRL + S saves the current note", \
                    "\n  CTRL + R brings all the notes to the front", \
                    "\n  CTRL + C inserts an unticked checkbox", \
                    "\n  CTRL + X inserts a ticked checkbox", \
                    "\n  CTRL + H inserts https://", \
                    "\n  CTRL + W inserts www.", \
                    "\n  CTRL + Q displays the Quick Access menu", \
                    "\n  CTRL + A lays out the notes", \
                    "\n  CTRL + T refresh note links", \
                    "\n\nAll your notes saved in the notes folder are automatically loaded when the application starts.", \
                    " Your notes are save automatically every 60 seconds and when you quit YAS Notes using the right-click", \
                    " Quit option.", \
                    "\n\nThere are two utility bars that can be shown or hidden. The option for these is also in the", \
                    " right-click menu.", \
                    "\n\nA handy feature is the ability to link notes to each other. Use double underscore __ before a", \
                    " word or words connected with single underscores. Then click ReLink or CTRL T. If the note exists", \
                    " it will be linked, if not, it will be created when you first click on the link.", \
                    "\n __Try_it_out.", \
                    "\n\nEnjoy!", \
                    "\n\n(This note has been created because there were no notes detected in the notes folder.)"


FIRST_SNIPS = [[("divider-scissors.snp"), ("---8<------8<---")], 
               [("divider-dashes.snp"), ("-=-=-=-=-=-=-=-=")],
               [("tick.snp"), ("✓")],
               [("star.snp"), ("★")],
                [("checkbox-unticked.snp"), ("[ ]")],
                [("checkbox-ticked.snp"), ("[✓]")],
                [("https.snp"), ("https:///")],
                [("www.snp"), ("www.")]
                ]

showEvalBar = -1
showButtonsBar = 1
autoSaveEnabled = 1
SAVETIMER = 60 # Interval in seconds between autosaves.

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

bgColour = "gold"
bgColourTitle = "grey95"
bgColourButtonActive = "grey94"
fgColour = "black"
hlbg = "grey85" # Highlight background
hlthick = 2 # Highlight thickness
tagColour = "grey"

note = [] # List of note objects
noteSN = 0 # Number of notes created and not cloesed or destroyed
timeStamp = datetime.datetime.now()
contextList = []

# Fone defaults
fontSizeNote = 11
fontSizeTitle = 8
fontPropertiesNoteFamily = "Courier"
fontPropertiesTitleFamily = "Arial"
fontPropertiesTitleStyle = "bold"
fontPropertiesNoteStyle = ""


### Note Class ###
class StickyApp(tk.Toplevel):
    def __init__(self, master): 
        super().__init__(master)
        global note
        global noteSN
        global timeStamp

        self.protocol("WM_DELETE_WINDOW", lambda: self.osClose())
        self.evalVar = tk.StringVar()
        self.evalFirstKeyPress = True
        noteSN += 1 # note counter
        note.append(self) # note object stack
        fontPropertiesNote = (fontPropertiesNoteFamily, fontSizeNote, fontPropertiesNoteStyle)
        fontPropertiesTitle = (fontPropertiesTitleFamily, fontSizeTitle, fontPropertiesTitleStyle)
        
        # Window title, colour and geometry
        timeStamp = datetime.datetime.now()
        self.title(timeStamp.strftime("%a %Y %b %d %H:%M:%S") + ".yas")
        printLog("Note created; title:", self.title())

        self.configure(background=bgColour)
        self.minsize(MIN_X, MIN_Y)
        self.maxsize(SCREENX, SCREENY)
        sizex = 510
        sizey = 310
        posx = int(screenxHalf - sizex + randint(0, 150))
        posy = int(screenyHalf - sizey + randint(0, 100))
        stickyGeometry = str(sizex)+"x"+str(sizey)+"+"+str(posx)+"+"+str(posy)
        self.geometry(stickyGeometry) # Size + position

        # Main Frame
        self.mainframe = tk.Frame(self, bg="white", relief='flat', highlightbackground=hlbg, highlightthickness=hlthick)
        self.mainframe.pack(fill = "both", expand = True)
        
        if showEvalBar == 1:
            # Eval bar
            self.evalbar = tk.Frame(self.mainframe, bg="white", relief='flat', highlightbackground=hlbg, highlightthickness=hlthick)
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
            self.titlebar = tk.Frame(self.mainframe, bg=bgColourTitle, relief='flat', highlightbackground=hlbg, highlightthickness=hlthick)
            self.titlebar.pack(fill="x", expand=False, side="top")

            # Note buttons
            self.newbutton = tk.Button(self.titlebar, text='New Note', bg=bgColour, cursor='hand2', font=fontPropertiesTitle)
            self.newbutton.pack(side="left", fill="x", expand=True, ipadx=BUTTON_IPAD_X, ipady=BUTTON_IPAD_Y, padx=BUTTON_PAD_X, pady=BUTTON_PAD_Y)
            self.newbutton.bind('<Button-1>', self.newNoteInter)
            self.newbutton = tk.Button(self.titlebar, text='(Re)Link', bg=bgColour, cursor='hand2', font=fontPropertiesTitle)
            self.newbutton.pack(side="left", fill="x", expand=True, ipadx=BUTTON_IPAD_X, ipady=BUTTON_IPAD_Y, padx=BUTTON_PAD_X, pady=BUTTON_PAD_Y)
            self.newbutton.bind('<Button-1>', self.linkNote)
            self.newbutton = tk.Button(self.titlebar, text="Rename", bg=bgColour, cursor="hand2", font = fontPropertiesTitle)
            self.newbutton.pack(side="left", fill="x", expand=True, ipadx=BUTTON_IPAD_X, ipady=BUTTON_IPAD_Y, padx=BUTTON_PAD_X, pady=BUTTON_PAD_Y)
            self.newbutton.bind("<Button-1>", self.renameNote)
            self.newbutton = tk.Button(self.titlebar, text='Save Note', bg=bgColour, cursor='hand2', font=fontPropertiesTitle)
            self.newbutton.pack(side="left", fill="x", expand = True, ipadx=BUTTON_IPAD_X, ipady=BUTTON_IPAD_Y, padx=BUTTON_PAD_X, pady=BUTTON_PAD_Y)
            self.newbutton.bind('<Button-1>', self.saveNote)
            #self.newbutton = tk.Button(self.titlebar, text='Close Note', bg=bgColour, cursor='hand2', font=fontPropertiesTitle)
            #self.newbutton.pack(side="left", fill="x", expand = True, ipadx=BUTTON_IPAD_X, ipady=BUTTON_IPAD_Y, padx=BUTTON_PAD_X, pady=BUTTON_PAD_Y)
            #self.newbutton.bind('<Button-1>', self.closeNote)
            self.newbutton = tk.Button(self.titlebar, text='Delete', bg=bgColour, cursor='hand2', font=fontPropertiesTitle)
            self.newbutton.pack(side="left", fill="x", expand = True, ipadx=BUTTON_IPAD_X, ipady=BUTTON_IPAD_Y, padx=BUTTON_PAD_X, pady=BUTTON_PAD_Y)
            self.newbutton.bind('<Button-1>', self.delNote)

        # Note main text widget
        self.textWindow = tk.Text(self.mainframe, width = 1, fg = fgColour, bg=bgColour, font=fontPropertiesNote, wrap="word")
        self.textWindow.pack(side='top',fill='both',expand=True)
        # Link / tag styling
        self.textWindow.tag_config('link', foreground=tagColour, underline=True)
        self.textWindow.tag_bind('link', '<Button-1>', self.linkClick)
        self.textWindow.tag_bind('link', '<Enter>', lambda e: self.textWindow.config(cursor='hand2'))
        self.textWindow.tag_bind('link', '<Leave>', lambda e: self.textWindow.config(cursor='arrow'))
        # Other bindings
        self.textWindow.bind("<Button-3>", self.displayRightMenu)
        self.textWindow.bind('<Control-s>', self.keyPressCTRL_S)
        self.textWindow.bind('<Control-n>', self.keyPressCTRL_N)
        self.textWindow.bind('<Control-r>', self.keyPressCTRL_R)
        self.textWindow.bind('<Control-c>', self.keyPressCTRL_C)
        self.textWindow.bind('<Control-x>', self.keyPressCTRL_X)
        self.textWindow.bind('<Control-h>', self.keyPressCTRL_H)
        self.textWindow.bind('<Control-w>', self.keyPressCTRL_W)
        self.textWindow.bind('<Control-a>', self.keyPressCTRL_A)
        self.textWindow.bind('<Control-z>', self.keyPressCTRL_Z)
        self.textWindow.bind('<Control-n>', self.displaySnipsMenu)
        self.textWindow.bind('<Control-q>', self.displayQuickMenu)
        self.textWindow.bind('<Control-m>', self.displayRightMenu)

        # Right-click popup menu
        self.popupMenu = tk.Menu(self.textWindow, tearoff = 0)
        self.colourCascade = tk.Menu(self.textWindow, tearoff = 0)
        self.fontColourCascade = tk.Menu(self.textWindow, tearoff = 0)
        self.snips = tk.Menu(self.textWindow, tearoff = 0)
        self.fontOptions = tk.Menu(self.textWindow, tearoff = 0)
        self.fontSizeCascade = tk.Menu(self.textWindow, tearoff = 0)
        # Context menu
        self.contextMenuCascade = tk.Menu(self.textWindow, tearoff = 0)

        # Open notes quick menu
        self.quickMenu = tk.Menu(self.textWindow, tearoff = 0)

        self.bgColourNeonCascade = tk.Menu(self.textWindow, tearoff = 0)
        self.bgColourAutumnCascade = tk.Menu(self.textWindow, tearoff = 0)
        self.bgColourSummerCascade = tk.Menu(self.textWindow, tearoff = 0)
        self.bgColourOceanCascade = tk.Menu(self.textWindow, tearoff = 0)

        self.popupMenu.add_command(label = "New Note", command=lambda:self.newNoteInter(None))
        self.popupMenu.add_command(label = "Open Note", command=lambda:openSpecifiedNote())
        self.popupMenu.add_command(label = "Save Note", command=lambda:self.saveNote(None))
        #self.popupMenu.add_command(label = "Close Note", command=lambda:self.closeNote(None))
        self.popupMenu.add_command(label = "Raise Notes", command=lambda:raiseNotes())
        self.popupMenu.add_command(label = "Reload Notes", command=lambda:reloadNotes())
        self.popupMenu.add_cascade(label = "List Contexts", menu=self.contextMenuCascade)
        self.popupMenu.add_command(label = "Type Context", command=lambda:newContext())
        #self.popupMenu.add_command(label = "Delete Note", command=lambda:self.delNote(None))
        self.popupMenu.add_separator()
        self.popupMenu.add_cascade(label = "Font Size", menu=self.fontSizeCascade)
        self.popupMenu.add_cascade(label = "Font Type", menu=self.fontOptions)
        self.popupMenu.add_cascade(label = "Font Colour", menu=self.fontColourCascade)
        self.popupMenu.add_cascade(label = "Colour Theme", menu=self.colourCascade)
        self.colourCascade.add_cascade(label = "Neon", menu=self.bgColourNeonCascade)
        self.colourCascade.add_cascade(label = "Autumn", menu=self.bgColourAutumnCascade)
        self.colourCascade.add_cascade(label = "Ocean", menu=self.bgColourOceanCascade)
        self.colourCascade.add_cascade(label = "Summer", menu=self.bgColourSummerCascade)
        self.popupMenu.add_cascade(label = "YAS Snips", menu=self.snips)
        self.popupMenu.add_separator()
        self.popupMenu.add_command(label = "Toggle Buttons", command=lambda: self.showHideButtons(None))
        self.popupMenu.add_command(label = "Toggle Eval Bar", command=lambda: self.showHideEval(None))
        self.popupMenu.add_command(label = "Toggle Autosave", command=lambda: toggleAutosave(None))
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

        # Create context menu from list
        def refreshContextMenu():
            printLog("Refreshing context menu using", str(contextList))
            self.contextMenuCascade.delete(0, "end") # Wipe menu first
            for menuItem in contextList:
                self.contextMenuCascade.add_command(label = menuItem, command=lambda menuItem = menuItem: newContext(menuItem))
                #printLog("refreshContextMenu says, menuItem =", menuItem)
        refreshContextMenu()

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

        ### INIT END ###

    def osClose(self):
        self.closeNote(None)
                
    def noteOpen(event, noteName):
        for obj in note:
            if noteName == obj.title():
                return(True, obj)
        return(False, obj)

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
            evalResult = self.noteEvalHelper(lineToEvaluate)
            self.evalVar.set(evalResult)
            self.evalFirstKeyPress = True

    def noteEval_StringBreaker(self, stringToBreak):
        termString = ""
        termList = []
        operatorList = []
        indexOp = 0
        for digit in stringToBreak:
            if digit.isdigit() == True or digit == ".": # If number or decimal point
                termString += digit # append to term 
            else:                       # Not number
                if digit != " ": # If digit is not a space character, do...
                    termList.append(termString) # If next term, build list of term
                    termString = ""             # clear termString
                    operatorList.append(digit) # build list of operators
                    indexOp += 1            # next operator
                else: # If digit is a space...
                    pass # ...ignore it.

        termList.append(termString) # Add final list of term
        return(termList, operatorList)

    def noteEvalTerms(self, terms, operators):
        index = 0
        term1 = 0
        result = Decimal(terms[0])

        for operator in operators:
            index += 1
            term1 = Decimal(terms[index])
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
    
    def displayQuickMenu(self, event):
        self.quickMenu.tk_popup(event.x_root, event.y_root)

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
       self.refreshQuickMenu()

       if noteSN < 1:
            root.destroy()
            quit()
       
    def noteOpen(self, noteName):
        for obj in note:
            if noteName == obj.title():
                return(True, obj)
        return(False, obj)
    
    def keyPressCTRL_S(self, event=None):
        self.saveNote(None)
    
    def keyPressCTRL_N(self, event=None):
        self.newNoteInter(None)
    
    def keyPressCTRL_R(self, event=None):
        raiseNotes()

    def keyPressCTRL_C(self, event=None):
        self.insertSnip(None, "checkbox-unticked.snp")

    def keyPressCTRL_X(self, event=None):
        self.insertSnip(None, "checkbox-ticked.snp")

    def keyPressCTRL_H(self, event=None):
        self.insertSnip(None, "https.snp")

    def keyPressCTRL_W(self, event=None):
        self.insertSnip(None, "www.snp")

    def keyPressCTRL_A(self, event=None):
        tileNotes()
    
    def keyPressCTRL_Z(self, event=None):
        self.linkNote(None)

    # Checks to see if note is already open.
    # If it is, simply lift it.
    # Otherwise, opens it.
    def openQuickNote(self, noteName):
        exist, obj = self.noteOpen(noteName) # Is the note already open?
        if exist == False:
            openNote(noteName)
        else:
            obj.lift()

    # Create quick menu items from *.yas files
    def refreshQuickMenu(self):
        chdir(DIR_NOTES)
        filesToLoad = glob.glob("*.yas")
        
        for obj in note: # For each currently active note...
            obj.quickMenu.delete(0, "end") # Wipe menu
            for index in range(len(filesToLoad)): # File name of each note saved
                menuItem = filesToLoad[index]
                obj.quickMenu.add_command(label = menuItem, command=lambda self = obj, menuItem = menuItem: self.openQuickNote(menuItem))

    def closeNote(self, event, override = False):
        global noteSN
        #printLog(noteSN)
        self.saveNote(None)
        if noteSN > 1 or override == True:
            note.remove(self)
            noteSN -= 1
            printLog("Withdrawing note" + self.title(), "- Notes still open:" + str(noteSN))
            self.withdraw()
            self.destroy()
            self.refreshQuickMenu()
        else:
            printLog("Not closing last note.")
            dialogueNote("Info", "Not closing last open note!\n\nUse the Quit option in the right-click menu to quit YAS Notes.", DIALOGUE_TIMER)

            
    def newNoteInter(self, event): # Created purely to save existing note before creating new note
        self.saveNote(None)
        newNote()
        self.refreshQuickMenu()

    
    def linkNote(self, event):
        # Find links in text and tag them as clickable links
        content = self.textWindow.get('1.0', tk.END)
        
        # Regex to find URLs
        #linkPattern = r'#\w+'
        linkPattern = r'__\w+'
        
        # Remove old link tags
        self.textWindow.tag_remove('link', '1.0', tk.END)
        
        # Find and tag each link
        for match in re.finditer(linkPattern, content):
            start = match.start()
            end = match.end()
            # Convert character position to Tkinter index
            start_idx = self.textWindow.index(f'1.0 + {start}c')
            end_idx = self.textWindow.index(f'1.0 + {end}c')
            self.textWindow.tag_add('link', start_idx, end_idx)
        
    def linkClick(self, event):
        # Get the clicked link text
        index = self.textWindow.index(f'@{event.x},{event.y}')
        link_start = self.textWindow.tag_prevrange('link', index + '+1c')
        
        if link_start:
            url = self.textWindow.get(link_start[0], link_start[1])

        linkSplit = url.split("_")
        linkNoteName = ""
        for index in range(len(linkSplit)):
            if index > 2:
                linkNoteName += " " + linkSplit[index]
            elif index > 1:
                linkNoteName += linkSplit[index]
                
        linkNoteName += ".yas"
        exist, obj = StickyApp.noteOpen(None, linkNoteName)

        if exist:
            obj.lift()
        elif path.exists(DIR_NOTES + linkNoteName):
            openNote(linkNoteName)
        else:
            newNote(linkNoteName)
            self.saveNote(linkNoteName)

        self.refreshQuickMenu()

    def renameNote(self, event):
        global noteSN
        oldName = self.title()
        newName = asksaveasfilename(filetypes=noteTypes, defaultextension="yas")
        newNameShort = newName.rsplit("/", 1)
        self.saveNote(None) # Save current note
        self.closeNote(None, True) # Close current note
        rename(oldName, newNameShort[1])
        openNote(newNameShort[1]) # Opening new note creates new object with new name
        printLog("Old name:" + oldName + "-> New name:" + newNameShort[1])
        self.refreshQuickMenu()

######

def raiseNotes():
    for noteToRaise in note:
        noteToRaise.lift()

def newNote(noteName = ""): 
    stickyNote = StickyApp(root) # Create note
    stickyNote.saveNote(None, noteName) # Save note
    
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
    stickyNote.linkNote(None)
    
def loadNotes():
    global noteSN
    noteSN = 0
    chdir(DIR_NOTES)
    filesToLoad = glob.glob("*.yas")
    index = 0
    content = ""
    printLog("Loading all notes...")
    
    if len(filesToLoad) < 1: # No notes found
        printLog("No notes found.")  
        chdir(DIR_NOTES)
        file = open("Welcome to YAS Notes!.yas", "w")
        for line in FIRST_NOTE_TEXT:
            file.write(line)
        file.close()
        noteSN += 1
        createFirstSnips()
        reloadNotes()
    else: # If notes do exist...
        for notes in filesToLoad:
            printLog("Loading all notes from " + DIR_NOTES, str(notes))
            chdir(DIR_NOTES)
            printLog("Current directory:", getcwd())
            file = open(notes,"r")
            content = file.readlines()
            stickyNote = StickyApp(root)
            stickyNote.title(filesToLoad[index]) 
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
            stickyNote.linkNote(None)
            index += 1
        stickyNote.refreshQuickMenu()
        printLog(str(index), "notes loaded.")
        printLog("Notes = ", str(notes))

def saveAllNotes(saveTimer = SAVETIMER):
    time.sleep(saveTimer)
    chdir(DIR_NOTES)
    printLog("Autosaving all notes to", DIR_NOTES)
    for noteToSave in note:
        printLog("Autosaving", noteToSave.title())
        noteToSave.saveNote(None)
    printLog("All notes autosaved.")
    saveAllNotes()

def reloadNotes():
    printLog("Closing all notes...")
    closeNotesInReverse()
    printLog("Note objects left active:", str(noteSN)) 
    loadNotes()

def quitNotes():
    for notes in note:
        notes.saveNote(None)
    savePreferences(PREFERENCES_FILENAME)
    quit()

def loadPreferences(PREFERENCES_FILENAME):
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
    # Globals
    file = open(BASE_DIR + PREFERENCES_GLOBAL_FILENAME, "w")
    for line in contextList:
        file.writelines(line)
        file.writelines("\n")
    file.close()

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
    for snip in FIRST_SNIPS:
        snipTitle, snipContent = snip
        printLog("Importing snip: ", snipTitle)
        stickyNote = StickyApp(root) # Create note
        stickyNote.textWindow.insert("1.0", snipContent)
        stickyNote.saveNote(None, snipTitle)
        printLog("Snip created: ", stickyNote.title())
        stickyNote.closeNote(None, True)
    printLog("Snips imported.")

def toggleAutosave(event):
    global autoSaveEnabled
    autoSaveEnabled = autoSaveEnabled * -1
    dialogueNote("Info", "Autosave set to " + str(autoSaveEnabled), 2000)
    printLog("Autosave feature toggled to", str(autoSaveEnabled))

### Dialogue window with button class
class DialogueWindow(tk.Toplevel):
    def __init__(self, master): 
        super().__init__(master)

        DIALOGUE_NOTE_SIZE_X = 300
        DIALOGUE_NOTE_SIZE_Y = 200

        fontPropertiesDialogue = (fontPropertiesNoteFamily, fontSizeNote, fontPropertiesNoteStyle)
        fontPropertiesDialogueTitle = (fontPropertiesTitleFamily, fontSizeTitle, fontPropertiesTitleStyle)

        self.configure(background=bgColour)
        self.minsize(DIALOGUE_NOTE_SIZE_X, DIALOGUE_NOTE_SIZE_Y)
        self.maxsize(DIALOGUE_NOTE_SIZE_X, DIALOGUE_NOTE_SIZE_Y)
        sizex = DIALOGUE_NOTE_SIZE_X
        sizey = DIALOGUE_NOTE_SIZE_Y
        posx = int(screenxHalf - (sizex / 2))
        posy = int(screenyHalf - (sizey / 2))
        stickyGeometry = str(sizex)+"x"+str(sizey)+"+"+str(posx)+"+"+str(posy)
        self.geometry(stickyGeometry) # Size + position
        self.attributes("-topmost", True)
        
        # Main Frame
        self.mainframe = tk.Frame(self, bg=bgColour, relief='flat', highlightbackground=hlbg, highlightthickness=hlthick)
        self.mainframe.pack(fill = "both", expand = True)
        # Titlebar
        self.titlebar = tk.Frame(self.mainframe, bg=bgColourTitle, relief='flat', highlightbackground=hlbg, highlightthickness=hlthick)
        self.titlebar.pack(fill="x", expand=True, side="top")
        self.newbutton = tk.Button(self.titlebar, text='Close', bg=bgColour, cursor='hand2', font=fontPropertiesDialogueTitle)
        self.newbutton.pack(side="top", fill="x", expand=True)
        self.newbutton.bind('<Button-1>', lambda _: self.destroy())
        # Text window
        self.textWindow = tk.Text(self.mainframe, width = 1, fg = fgColour, bg=bgColour, font=fontPropertiesDialogue, wrap="word")
        self.textWindow.pack(side='bottom',fill='x',expand=True)

    def selfDestruct(self, destructTimer):
        self.after(destructTimer, lambda: self.destroy())

###

### Feedback window class
class FeedbackWindow(tk.Toplevel):
    def __init__(self, master): 
        super().__init__(master)

        DIALOGUE_NOTE_SIZE_X = 200
        DIALOGUE_NOTE_SIZE_Y = 100

        self.user_submit = tk.StringVar()

        fontPropertiesDialogue = (fontPropertiesNoteFamily, fontSizeNote, fontPropertiesNoteStyle)
        fontPropertiesDialogueTitle = (fontPropertiesTitleFamily, fontSizeTitle, fontPropertiesTitleStyle)

        self.configure(background=bgColour)
        self.minsize(DIALOGUE_NOTE_SIZE_X, DIALOGUE_NOTE_SIZE_Y)
        self.maxsize(DIALOGUE_NOTE_SIZE_X, DIALOGUE_NOTE_SIZE_Y)
        sizex = DIALOGUE_NOTE_SIZE_X
        sizey = DIALOGUE_NOTE_SIZE_Y
        posx = int(screenxHalf - (sizex / 2))
        posy = int(screenyHalf - (sizey / 2))
        stickyGeometry = str(sizex)+"x"+str(sizey)+"+"+str(posx)+"+"+str(posy)
        self.geometry(stickyGeometry) # Size + position
        self.attributes("-topmost", True)
        
        # Main Frame
        self.mainframe = tk.Frame(self, bg=bgColour, relief='flat', highlightbackground=hlbg, highlightthickness=hlthick)
        self.mainframe.pack(fill = "both", expand = True)
        # Button bar
        self.titlebar = tk.Frame(self.mainframe, bg=bgColourTitle, relief='flat', highlightbackground=hlbg, highlightthickness=hlthick)
        self.titlebar.pack(fill="none", expand=False, side="bottom")
        self.newbutton = tk.Button(self.titlebar, text='Submit', bg=bgColour, cursor='hand2', font=fontPropertiesDialogueTitle)
        self.newbutton.pack(side="bottom", fill="none", expand=False)
        self.newbutton.bind('<Button-1>', lambda _: self.user_submit.set("submitted"))
        # Text window
        self.textWindow = tk.Entry(self.mainframe, width = 1, fg = fgColour, bg="white", font=fontPropertiesDialogue)
        self.textWindow.pack(side='top',fill='x',expand=True)
        self.textWindow.bind('<Return>', lambda _: self.user_submit.set("submitted"))
        self.textWindow.focus()
###

def dialogueNote(dialogueType="Dialogue Test", dialogueText="", destructTimer = 0):
    dialogue = DialogueWindow(root)
    dialogue.title(dialogueType)
    
    if dialogueText != "":
        dialogue.textWindow.insert("1.0", dialogueText)
    if destructTimer > 0:
        dialogue.selfDestruct(destructTimer)

def feedbackNote(dialogueType="Feedback Test", dialogueText=""):
    dialogue = FeedbackWindow(root)
    dialogue.title(dialogueType)
    dialogue.wait_variable(dialogue.user_submit)
    userFeedback = dialogue.textWindow.get()
    dialogue.destroy()
    return(userFeedback)
###

def tileNotes():
    # Source - https://stackoverflow.com/a/78162706
    # Posted by stardust
    # Retrieved 2026-06-17, License - CC BY-SA 4.0
    title_bar_height = root.winfo_rooty() - root.winfo_y()
    # outer_window_height = root.winfo_height() + title_bar_height
    if showButtonsBar == 1:
        title_bar_height = title_bar_height * 1

    noteSQRT = sqrt(noteSN)
    # Columns = get sqrt of number of notes and round up
    noteColumns = ceil(noteSQRT)
    # Rows 
    noteRows = ceil(noteSQRT)
    # Width of notes
    noteWidth = int(SCREENX / noteColumns)
    # Height of notes
    #noteHeight = int(((SCREENY / noteRows) - title_bar_height) - (BUFFER_HEIGHT / noteSN))
    noteHeight = int(((SCREENY - BUFFER_HEIGHT) / noteRows) - title_bar_height)
    # Position X of each note
    listPosX = []
    for item in range(noteColumns):
        tempx = int(noteWidth * item)
        listPosX.append(tempx)
    # printLog("notesSN:", noteSN, "noteColumns:", noteColumns, "Note width:", noteWidth, "Note positions X:", listPosX, "Screen Width:", SCREENX)
    # Position Y of each note
    listPosY = []
    for item in range(noteRows+1):
        tempy = int(((noteHeight + title_bar_height) * item) + OFFSET_TOP)
        listPosY.append(tempy)
    # printLog("notesSN:", noteSN, "noteRows:", noteRows, "Note height:", noteHeight, "Note positions y:", listPosY, "Screen height:", SCREENY)
    # Layout notes according to listPosX & Y
    x, y, i = 0, 0, 0
    while y < noteColumns:
        x = 0
        while x < noteRows:
            #printLog(i, x, y)    
            stickyGeometry = str(noteWidth)+"x"+str(noteHeight)+"+"+str(listPosX[x])+"+"+str(listPosY[y])
            note[i].geometry(stickyGeometry) # Size + position
            i += 1 # Next note in note stack
            x += 1
            if i > noteSN - 1:
                #printLog("noteSN limit reached.")
                break
        if i > noteSN - 1:
            #printLog("noteSN limit reached.")
            break
        y += 1

def startAutosave():
    root.config()
    thread = threading.Thread(target=saveAllNotes, daemon=True)
    thread.start()
    printLog("Autosave thread started.")

def changeContext(contextName = "default"):
    global dir_context
    #printLog("!!! changeContext says, contextName =", contextName)
    if contextName[0] == "/":
        tempName = contextName.rsplit("/", 1)
        contextName = tempName[1]
    chdir(BASE_DIR)
    printLog("Checking directory exists...")
    if not path.exists(contextName):
        printLog("Directory does not exist. Creating in current directory", BASE_DIR)
        makedirs(contextName)
    
    #printLog("!!! contextList =", contextList, "contextName =", contextName)
    if contextName in contextList:
        contextList.remove(contextName)
        printLog("Removed", contextName, "from contextList.")
    
    contextList.insert(0, contextName)

    printLog("contextList updated to:", str(contextList))

    dir_context = contextName
    printLog("Changing context to", dir_context)
    chdir(BASE_DIR + dir_context)

def newContext(getContext = ""):
    #printLog("!!! newContext says, getContext =", getContext)
    if getContext == "":
        getContext = feedbackNote("Enter context...").lower()
    printLog("Closing all notes...")
    closeNotesInReverse()
    changeContext(getContext)
    printLog("getContext set to:", getContext)
    savePreferences(PREFERENCES_FILENAME)
    printLog("New context:", dir_context)
    startup()

def closeNotesInReverse():
    index = 0
    for i in range(len(note)-1,-1,-1): # Reverse order to avoid Python list reconfiguration
        note[i].closeNote(None, True)
        index += 1

# These paths are dependant upon the context/bas dir
def refreshPaths():
    global DIR_RESOURCES
    global DIR_NOTES
    global DIR_SNIPS
    global DIR_LOG_NOTE
    global PREFERENCES_FILENAME
    global LOGGING_OUTPUT

    DIR_RESOURCES = BASE_DIR + dir_context + "/resources/"
    DIR_NOTES =  BASE_DIR + dir_context + "/notes/"
    DIR_SNIPS =  BASE_DIR + dir_context + "/snips/"
    DIR_LOG_NOTE =  BASE_DIR + dir_context + "/resources/"
    PREFERENCES_FILENAME = DIR_RESOURCES + "yas_preferences.config"
    LOGGING_OUTPUT = DIR_LOG_NOTE + LOG_NOTE_NAME

def readGlobalPrefs(directory = BASE_DIR, prefsFile = PREFERENCES_GLOBAL_FILENAME):
    global dir_context

    if path.exists(directory + prefsFile): # if global prefs exist, load context string
        printLog("Global prefs file exists at", directory + prefsFile)
        file = open(directory + prefsFile, "r")
        content = file.readlines()
        file.close()
        printLog("Content of global prefs:", str(content))
        dir_context = content[0].strip()
        printLog("Context read:", dir_context)
        
        if dir_context[0] == "/":
            tempName = dir_context.rsplit("/", 1)
            dir_context = tempName[1]
        
        # Read in context list
        for contextName in content:
            if contextName.strip() not in contextList:
                contextList.append(contextName.strip())
                printLog("Adding", contextName.strip(), "to context menu.")
            else:
                printLog("Skipping appending context", contextName)
    else:                                 
        if dir_context[0] == "/":
            tempName = dir_context.rsplit("/", 1)  
            dir_context = tempName[1]

        printLog("Global prefs file does not exist in", directory)
        file = open(directory + prefsFile, "w")
        file.writelines(dir_context)
        file.close()
        printLog("Created", directory + prefsFile, "with context", dir_context)
    return(dir_context)
####

def startup():
    readGlobalPrefs()
    refreshPaths()
    chdir(BASE_DIR + dir_context)
    checkPaths()
    setupLogging()
    printLog("\n\nYAS Notes started in", dir_context)
    loadPreferences(PREFERENCES_FILENAME)
    root.withdraw() # Hide root window
    loadNotes()
    raiseNotes()
    dialogueNote("Info", str(noteSN) + " YAS Notes loaded.", DIALOGUE_TIMER)

startup()   
if autoSaveEnabled == 1:
    startAutosave() # Start Tkinter schedule to autosave active notes
root.mainloop()