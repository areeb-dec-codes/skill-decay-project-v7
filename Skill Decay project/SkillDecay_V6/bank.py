import random
# Original practice questions; not an official university question bank.
DATA={
'DSA': [('Arrays','Array index access complexity?','O(1)','O(n)','O(log n)'),('Linked Lists','A singly linked node stores a link to?','Next node','Every node','Root'),('AVL','Maximum absolute balance factor?','1','2','3'),('BST','Which traversal returns sorted keys?','Inorder','Preorder','Postorder'),('Hashing','Two keys mapping to one bucket is called?','Collision','Rotation','Traversal'),('Sorting','Worst-case quicksort complexity?','O(n²)','O(1)','O(log n)'),('Graphs','Which structure supports BFS?','Queue','Stack','Heap'),('Huffman Coding','Frequent symbols generally receive?','Shorter codes','Longer codes','Equal codes')],
'ITM':[('Management','Which function sets objectives?','Planning','Controlling','Staffing'),('Leadership','Expert power comes from?','Knowledge','Punishment','Job title'),('Communication','Feedback verifies?','Understanding','Salary','Authority'),('Planning','A contingency plan addresses?','Alternative scenarios','Only past events','Payroll'),('Motivation','Recognition is an example of?','Nonfinancial reward','Punishment','Noise'),('Control','Control compares results against?','Standards','Rumors','Job titles')],
'MVC':[('Partial Derivatives','Partial derivative of x²y with respect to x?','2xy','x²','2x'),('Multiple Integrals','Double integral of 1 over unit square?','1','2','0'),('Limits','Different path limits imply?','Limit does not exist','Limit is zero','Limit is one'),('Contour Maps','A contour joins points of equal?','Function value','Slope','Distance'),('Fourier Series','Fourier series uses?','Sines and cosines','Only polynomials','Only logarithms'),('Gradient','Gradient points toward steepest?','Increase','Decrease','Constant value')],
'SE':[('Requirements','Response time is typically a?','Nonfunctional requirement','Use case actor','Database key'),('Agile','A sprint is a?','Timeboxed iteration','Database table','Final release only'),('UML','Sequence diagrams emphasize?','Message order','Table keys','Color palette'),('System Modeling','Context diagram shows?','System boundary','Source code','CPU registers'),('Architecture','Presentation layer handles?','User interaction','Disk sectors','Password hashing only'),('Testing','Boundary testing targets?','Input edges','Only random values','Only UI colors')],
'PST':[('History','Pakistan became independent in?','1947','1956','1973'),('Constitution','Current constitution was adopted in?','1973','1947','1962'),('Geography','Karachi lies in which province?','Sindh','Punjab','Balochistan'),('Ideology','Lahore Resolution was adopted in?','1940','1930','1950'),('Social Issues','Literacy programs primarily address?','Education access','Road width','Currency exchange'),('History','First constitution of Pakistan dates to?','1956','1973','1940')],
'Fehm-ul-Quran':[('Vocabulary','Arabic kitab means?','Book','Door','Water'),('Grammar','Ism generally refers to?','Noun','Verb','Particle'),('Singular/Plural','Kutub is the plural of?','Kitab','Bab','Qalam'),('Vocabulary','Arabic ilm means?','Knowledge','Travel','Food'),('Grammar','Fil generally refers to?','Verb','Noun','Number'),('Translation','Salam means?','Peace','Book','Night')]
}
def pool(category,topic='',difficulty='Mixed'):
 rows=DATA.get(category,[]); out=[]
 for t,q,a,b,c in rows:
  if topic and topic!=t:continue
  out.append((q,[a,b,c],0,t,'Easy',f'Correct concept: {a}.'))
  out.append((f'Which topic best matches this concept: {a}?',[t,'Unrelated terminology','None of these'],0,t,'Medium',f'This concept belongs to {t}.'))
 if category=='MVC' and (not topic or topic=='Partial Derivatives'):
  for n in range(2,10):out.append((f'At x=2, y=3, what is ∂({n}x²y)/∂x?',[str(12*n),str(6*n),str(4*n)],0,'Partial Derivatives','Hard','Differentiate with y constant: 2nxy.'))
 if category=='DSA' and (not topic or topic=='Arrays'):
  for n in range(3,11):out.append((f'An array has {n} elements. How many shifts to insert at index 0?', [str(n),str(n-1),'0'],0,'Arrays','Hard','All existing elements shift one position.'))
 return [r for r in out if difficulty=='Mixed' or r[4]==difficulty]
