from sfx import *
for i in range(1,len(T)):add(x,whoosh(),T[i]["start"]-.17,.5)
add(x,thud(),A(0,"rat"),.9)
for s,w in((1,"ninety"),(1,"dusty"),(1,"almost"),(2,"nine"),(4,"thomas"),(4,"strych"),(4,"brandy"),(4,"egg"),(5,"halluc"),(6,"gold")):add(x,pop(),A(s,w),.6)
for o in(0,.26):add(x,horn(),A(2,"car",0,o),.8)
add(x,cheer(max(.5,A(3,"disq")-A(3,"")-.5)),A(3,"")+.4,.5)
for a in(A(3,"disq"),):add(x,thud(),a,.95)
add(x,ding(),A(6,'gold'),.8)
mix()
